"""
Knowledge Graph Builder & Visualizer
Extracts entities and relationships from industrial documents
"""
import json
import re
from typing import List, Dict, Tuple
from dataclasses import dataclass, field


@dataclass
class KGEntity:
    id: str
    label: str
    entity_type: str  # equipment, document, person, standard, location, procedure
    properties: dict = field(default_factory=dict)


@dataclass
class KGRelationship:
    source: str
    target: str
    relationship: str
    properties: dict = field(default_factory=dict)


class KnowledgeGraphBuilder:
    """Builds a knowledge graph from industrial documents using pattern extraction."""

    # Entity patterns for industrial documents
    EQUIPMENT_PATTERNS = [
        r'(?:Pump|Compressor|Heat Exchanger|Heater|Valve|Separator|Column|Vessel|Tank|Motor|Blower|Agitator)\s+[A-Z]?-?\d{3}[A-Z]?',
        r'[A-Z]-\d{3}[A-Z]?',
        r'\d{3}-[A-Z]-\d{3}[A-Z]?',
        r'Tag Number:\s*(\d{3}-[A-Z]+-\d{3}[A-Z]?)',
        r'PSV-\d{3}',
    ]

    PERSON_PATTERNS = [
        r'(?:Completed by|Approved by|Reported by):\s*([A-Z][a-z]+\.?\s+[A-Z][a-z]+(?:murthy|esh|am|an|ar)?)',
    ]

    STANDARD_PATTERNS = [
        r'OISD[- ](?:Standard\s+)?\d{3}',
        r'Factory Act[^.]*Section\s+\d+[A-Z]?',
        r'IBR[/ ](?:Regulation\s+)?\d{3}',
        r'API\s+\d{3}',
        r'IS\s+\d{4,5}',
        r'OSHA\s+\d+\s+CFR\s+\d+\.\d+',
    ]

    WORK_ORDER_PATTERNS = [
        r'WO-\d{4}-\d{4}',
        r'ECR-\d{4}-\d{3}',
    ]

    LOCATION_PATTERNS = [
        r'Unit-\d+,?\s*Area\s+[A-Z](?:,\s*[^,\n]+)?',
        r'Location:\s*([^\n]+)',
    ]

    SOP_PATTERNS = [
        r'SOP-[A-Z]+-\d{3}',
    ]

    def __init__(self):
        self.entities: Dict[str, KGEntity] = {}
        self.relationships: List[KGRelationship] = []

    def _add_entity(self, entity_id: str, label: str, entity_type: str, **props):
        clean_id = re.sub(r'[^a-zA-Z0-9_-]', '_', entity_id)
        if clean_id not in self.entities:
            self.entities[clean_id] = KGEntity(
                id=clean_id, label=label, entity_type=entity_type, properties=props
            )

    def _add_relationship(self, source: str, target: str, rel_type: str, **props):
        src = re.sub(r'[^a-zA-Z0-9_-]', '_', source)
        tgt = re.sub(r'[^a-zA-Z0-9_-]', '_', target)
        if src in self.entities and tgt in self.entities:
            self.relationships.append(
                KGRelationship(source=src, target=tgt, relationship=rel_type, properties=props)
            )

    def extract_from_text(self, text: str, source_file: str = "unknown"):
        """Extract entities and relationships from text."""
        # Add source document as entity
        doc_id = re.sub(r'[^a-zA-Z0-9_-]', '_', source_file)
        self._add_entity(doc_id, source_file, "document", file=source_file)

        # Extract equipment
        for pattern in self.EQUIPMENT_PATTERNS:
            for match in re.finditer(pattern, text):
                equip = match.group(0).strip()
                tag = match.group(1) if match.lastindex else equip
                equip_id = re.sub(r'[^a-zA-Z0-9_-]', '_', tag)
                self._add_entity(equip_id, tag, "equipment")
                self._add_relationship(doc_id, equip_id, "REFERENCES")

        # Extract people
        for pattern in self.PERSON_PATTERNS:
            for match in re.finditer(pattern, text):
                person = match.group(1).strip()
                person_id = re.sub(r'[^a-zA-Z0-9_-]', '_', person)
                self._add_entity(person_id, person, "person")
                self._add_relationship(person_id, doc_id, "AUTHORED")

        # Extract standards/regulations
        for pattern in self.STANDARD_PATTERNS:
            for match in re.finditer(pattern, text):
                std = match.group(0).strip()
                std_id = re.sub(r'[^a-zA-Z0-9_-]', '_', std)
                self._add_entity(std_id, std, "standard")
                self._add_relationship(doc_id, std_id, "COMPLIES_WITH")

        # Extract work orders / ECRs
        for pattern in self.WORK_ORDER_PATTERNS:
            for match in re.finditer(pattern, text):
                wo = match.group(0).strip()
                wo_id = re.sub(r'[^a-zA-Z0-9_-]', '_', wo)
                self._add_entity(wo_id, wo, "work_order")
                self._add_relationship(doc_id, wo_id, "CONTAINS")

        # Extract locations
        for pattern in self.LOCATION_PATTERNS:
            for match in re.finditer(pattern, text):
                loc = match.group(1).strip() if match.lastindex else match.group(0).strip()
                if len(loc) < 100:
                    loc_id = re.sub(r'[^a-zA-Z0-9_-]', '_', loc[:40])
                    self._add_entity(loc_id, loc[:40], "location")

        # Extract SOPs
        for pattern in self.SOP_PATTERNS:
            for match in re.finditer(pattern, text):
                sop = match.group(0).strip()
                sop_id = re.sub(r'[^a-zA-Z0-9_-]', '_', sop)
                self._add_entity(sop_id, sop, "procedure")

        # Build cross-entity relationships
        self._build_cross_references(text)

    def _build_cross_references(self, text: str):
        """Build relationships between entities found in the same context."""
        # Equipment-to-WorkOrder relationships
        equipment_ids = [e.id for e in self.entities.values() if e.entity_type == "equipment"]
        wo_ids = [e.id for e in self.entities.values() if e.entity_type == "work_order"]

        # Find co-occurrence in text blocks
        blocks = text.split("================================================================")
        for block in blocks:
            block_equip = []
            block_wo = []
            block_standards = []
            block_sops = []

            for eid in equipment_ids:
                label = self.entities[eid].label
                if label in block:
                    block_equip.append(eid)

            for wid in wo_ids:
                label = self.entities[wid].label
                if label in block:
                    block_wo.append(wid)

            for sid, entity in self.entities.items():
                if entity.entity_type == "standard" and entity.label in block:
                    block_standards.append(sid)

            for pid, entity in self.entities.items():
                if entity.entity_type == "procedure" and entity.label in block:
                    block_sops.append(pid)

            # Connect equipment to work orders
            for eq in block_equip:
                for wo in block_wo:
                    self._add_relationship(eq, wo, "HAS_WORK_ORDER")
                for std in block_standards:
                    self._add_relationship(eq, std, "GOVERNED_BY")
                for sop in block_sops:
                    self._add_relationship(eq, sop, "FOLLOWS_PROCEDURE")

    def build_from_documents(self, documents: List[dict]):
        """Build knowledge graph from a list of document dicts."""
        for doc in documents:
            text = doc.get("content", doc.get("page_content", ""))
            source = doc.get("source_file", doc.get("source", "unknown"))
            self.extract_from_text(text, source)

    def get_graph_data(self) -> dict:
        """Return graph data in a format suitable for visualization."""
        nodes = []
        edges = []

        # Color mapping for entity types
        color_map = {
            "equipment": "#6366f1",    # Indigo
            "document": "#06b6d4",     # Cyan
            "person": "#10b981",       # Emerald
            "standard": "#f59e0b",     # Amber
            "work_order": "#8b5cf6",   # Violet
            "location": "#ec4899",     # Pink
            "procedure": "#14b8a6",    # Teal
        }

        size_map = {
            "equipment": 30,
            "document": 25,
            "person": 20,
            "standard": 25,
            "work_order": 20,
            "location": 18,
            "procedure": 22,
        }

        for entity in self.entities.values():
            nodes.append({
                "id": entity.id,
                "label": entity.label,
                "type": entity.entity_type,
                "color": color_map.get(entity.entity_type, "#94a3b8"),
                "size": size_map.get(entity.entity_type, 20),
            })

        for rel in self.relationships:
            edges.append({
                "source": rel.source,
                "target": rel.target,
                "label": rel.relationship,
            })

        return {"nodes": nodes, "edges": edges}

    def get_stats(self) -> dict:
        """Get statistics about the knowledge graph."""
        type_counts = {}
        for entity in self.entities.values():
            type_counts[entity.entity_type] = type_counts.get(entity.entity_type, 0) + 1

        rel_counts = {}
        for rel in self.relationships:
            rel_counts[rel.relationship] = rel_counts.get(rel.relationship, 0) + 1

        return {
            "total_entities": len(self.entities),
            "total_relationships": len(self.relationships),
            "entity_types": type_counts,
            "relationship_types": rel_counts,
        }

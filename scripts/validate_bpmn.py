"""Run XML and structural checks on the repository's BPMN collaboration.

This is not a BPMN 2.0 schema validator or an editor rendering check.
"""

import argparse
import xml.etree.ElementTree as ET
from collections import defaultdict, deque
from pathlib import Path


NS = {
    "bpmn": "http://www.omg.org/spec/BPMN/20100524/MODEL",
    "bpmndi": "http://www.omg.org/spec/BPMN/20100524/DI",
}
REFERENCE_ATTRIBUTES = {"processRef", "messageRef", "sourceRef", "targetRef", "bpmnElement", "default"}


def local_name(tag):
    return tag.rsplit("}", 1)[-1]


def reachable(starts, adjacency):
    seen = set(starts)
    pending = deque(starts)
    while pending:
        current = pending.popleft()
        for following in adjacency[current]:
            if following not in seen:
                seen.add(following)
                pending.append(following)
    return seen


def validate(path):
    root = ET.parse(path).getroot()
    elements = list(root.iter())
    identifiers = [element.get("id") for element in elements if element.get("id")]
    duplicate_ids = sorted({identifier for identifier in identifiers if identifiers.count(identifier) > 1})
    if duplicate_ids:
        raise ValueError("Duplicate BPMN IDs: " + ", ".join(duplicate_ids))
    known_ids = set(identifiers)

    unresolved = []
    for element in elements:
        for attribute, value in element.attrib.items():
            if local_name(attribute) in REFERENCE_ATTRIBUTES and value not in known_ids:
                unresolved.append("%s.%s -> %s" % (element.get("id", local_name(element.tag)), local_name(attribute), value))
        if local_name(element.tag) == "flowNodeRef" and (element.text or "").strip() not in known_ids:
            unresolved.append("flowNodeRef -> %s" % (element.text or "").strip())
    if unresolved:
        raise ValueError("Unresolved BPMN references: " + "; ".join(unresolved))

    processes = root.findall("bpmn:process", NS)
    participants = root.findall("bpmn:collaboration/bpmn:participant", NS)
    if len(processes) != 2 or len(participants) != 2:
        raise ValueError("Expected exactly two BPMN processes and two collaboration participants")
    process_ids = {process.get("id") for process in processes}
    participant_processes = [participant.get("processRef") for participant in participants]
    if len(set(participant_processes)) != 2 or set(participant_processes) != process_ids:
        raise ValueError("Each participant must reference a different process")

    process_for_node = {}
    process_stats = []
    for process in processes:
        flow_nodes = [
            element
            for element in process.iter()
            if local_name(element.tag).lower().endswith(("event", "task", "gateway"))
        ]
        node_ids = {node.get("id") for node in flow_nodes}
        if None in node_ids:
            raise ValueError("A flow node is missing its id")
        for node_id in node_ids:
            process_for_node[node_id] = process.get("id")
        starts = [node.get("id") for node in flow_nodes if local_name(node.tag) == "startEvent"]
        ends = [node.get("id") for node in flow_nodes if local_name(node.tag) == "endEvent"]
        if not starts or not ends:
            raise ValueError("Process %s needs at least one start and one end event" % process.get("id"))

        forward = defaultdict(set)
        reverse = defaultdict(set)
        outgoing = defaultdict(set)
        sequence_flows = process.findall("bpmn:sequenceFlow", NS)
        for flow in sequence_flows:
            source = flow.get("sourceRef")
            target = flow.get("targetRef")
            if source not in node_ids or target not in node_ids:
                raise ValueError("Sequence flow %s must connect nodes in its own process" % flow.get("id"))
            forward[source].add(target)
            reverse[target].add(source)
            outgoing[source].add(flow.get("id"))

        reached = reachable(starts, forward)
        can_finish = reachable(ends, reverse)
        if reached != node_ids:
            raise ValueError("Process %s has nodes unreachable from a start: %s" % (process.get("id"), sorted(node_ids - reached)))
        if can_finish != node_ids:
            raise ValueError("Process %s has nodes without a path to an end: %s" % (process.get("id"), sorted(node_ids - can_finish)))

        for gateway in (node for node in flow_nodes if local_name(node.tag).lower().endswith("gateway")):
            gateway_flows = outgoing[gateway.get("id")]
            if len(gateway_flows) < 2:
                raise ValueError("Gateway %s must have at least two outgoing paths" % gateway.get("id"))
            default_flow = gateway.get("default")
            if default_flow and default_flow not in gateway_flows:
                raise ValueError("Gateway %s default is not one of its outgoing flows" % gateway.get("id"))
        process_stats.append((process.get("id"), len(flow_nodes), len(sequence_flows)))

    message_flows = root.findall("bpmn:collaboration/bpmn:messageFlow", NS)
    if len(message_flows) < 2:
        raise ValueError("The collaboration needs cross-process message flows")
    for flow in message_flows:
        source_process = process_for_node.get(flow.get("sourceRef"))
        target_process = process_for_node.get(flow.get("targetRef"))
        if not source_process or not target_process or source_process == target_process:
            raise ValueError("Message flow %s must connect nodes in different processes" % flow.get("id"))
        if not flow.get("messageRef"):
            raise ValueError("Message flow %s has no message definition" % flow.get("id"))

    plane = root.find(".//bpmndi:BPMNPlane", NS)
    if plane is None:
        raise ValueError("No BPMNDiagram/BPMNPlane layout was found")
    shape_targets = {shape.get("bpmnElement") for shape in plane.findall("bpmndi:BPMNShape", NS)}
    edge_targets = {edge.get("bpmnElement") for edge in plane.findall("bpmndi:BPMNEdge", NS)}
    missing_shapes = set(process_for_node) - shape_targets
    all_flows = {
        flow.get("id")
        for process in processes
        for flow in process.findall("bpmn:sequenceFlow", NS)
    } | {flow.get("id") for flow in message_flows}
    missing_edges = all_flows - edge_targets
    if missing_shapes or missing_edges:
        raise ValueError("BPMN DI is incomplete (missing shapes: %s; missing edges: %s)" % (sorted(missing_shapes), sorted(missing_edges)))

    return {
        "processes": len(processes),
        "participants": len(participants),
        "message_flows": len(message_flows),
        "nodes": sum(node_count for _process_id, node_count, _flow_count in process_stats),
        "sequence_flows": sum(flow_count for _process_id, _node_count, flow_count in process_stats),
        "process_stats": process_stats,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "path",
        nargs="?",
        default=Path(__file__).resolve().parents[1] / "bpmn" / "order_to_stock_replenishment.bpmn",
        type=Path,
        help="BPMN file to inspect (defaults to the canonical repository diagram)",
    )
    args = parser.parse_args()
    result = validate(args.path)
    print(
        "PASS XML and BPMN structural checks: %(processes)s processes, %(participants)s participants, "
        "%(nodes)s nodes, %(sequence_flows)s sequence flows, %(message_flows)s message flows" % result
    )
    print("This check does not replace BPMN 2.0 schema validation or editor rendering.")


if __name__ == "__main__":
    main()

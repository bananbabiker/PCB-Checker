import gerber
from gerber.primitives import Line, Arc
from shapely.geometry import Point
from typing import List, Tuple
import math
import os

min_trace_spacing = 0.00002
min_drill_spacing = 0.8

min_drill_diameter = 0.400
max_drill_diameter = 6.0

trace_lines_list = []
trace_arc_list = []

class Point:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y

    def distance_to(self, other: 'Point') -> float:
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
    
    def __repr__(self):
        return f"Point({self.x:.3f}, {self.y:.3f})"
    
class GeomLine:
    def __init__(self, start: Point, end: Point):
        self.start = start
        self.end = end

        def __repr__(self):
            return f"Line({self.start} -> {self.end})"
        
class GeomArc:
    def __init__(self, center: Point, start: Point, end: Point, radius: float):
        self.center = center
        self.start = start
        self.end = end
        self.radius = radius

    def __repr__(self):
        return f"Arc(center={self.center}, radius={self.radius:.3f})"

class DrillHole:
    def __init__(self, x: float, y: float, diameter: float):
        self.x = x
        self.y = y
        self.diameter = diameter
        self.position = Point(x, y)


def point_to_line_distance(point: Point, line: GeomLine) -> tuple[float, Point]:
    AB = Point(line.end.x - line.start.x, line.end.y - line.start.y)
    AP = Point(point.x - line.start.x, point.y - line.start.y)

    AB_squared = AB.x * AB.x + AB.y * AB.y
    if AB_squared == 0:
        return line.start.distance_to(point), line.start
    
    AB_AP_dot = AB.x * AP.x + AB.y * AP.y
    t = max(0, min(1, AB_AP_dot / AB_squared))

    closest_point = Point(line.start.x + t * AB.x, line.start.y + t * AB.y)

    return point.distance_to(closest_point), closest_point

def line_to_line_distance(line1: GeomLine, line2: GeomLine) -> Tuple[float, Point, Point]:
    distances = []

    dist1, closest1 = point_to_line_distance(line1.start, line2)
    distances.append((dist1, line1.start, closest1))

    dist2, closest2 = point_to_line_distance(line1.end, line2)
    distances.append((dist2, line1.end, closest2))

    dist3, closest3 = point_to_line_distance(line2.start, line1)
    distances.append((dist3, line2.start, closest3))

    dist4, closest4 = point_to_line_distance(line2.end, line1)
    distances.append((dist4, line2.end, closest4))

    min_dist_info = min(distances, key=lambda x: x[0])
    return min_dist_info

def point_to_arc_distance(point: Point, arc: GeomArc) -> Tuple[float, Point]:
    center_to_point = point.distance_to(arc.center)

    if center_to_point == 0:
        return arc.radius, arc.start
    
    dx = point.x - arc.center.x
    dy = point.y - arc.center.y

    norm_dx = dx / center_to_point
    norm_dy = dy / center_to_point

    circle_point = Point(arc.center.x + arc.radius * norm_dx, arc.center.y + arc.radius * norm_dy)

    if center_to_point > arc.radius:
        distance = center_to_point - arc.radius
    else:
        distance = arc.radius - center_to_point

    return distance, circle_point

def line_to_arc_distance(line: GeomLine, arc: GeomArc) -> Tuple[float, Point, Point]:
    distances = []

    dist1, arc_point1 = point_to_arc_distance(line.start, arc)
    distances.append((dist1, line.start, arc_point1))
    
    dist2, arc_point2 = point_to_arc_distance(line.end, arc)
    distances.append((dist2, line.end, arc_point2))

    dist1, arc_point1 = point_to_arc_distance(line.start, arc)
    distances.append((dist1, line.start, arc_point1))
    
    dist2, arc_point2 = point_to_arc_distance(line.end, arc)
    distances.append((dist2, line.end, arc_point2))
    
    min_dist_info = min(distances, key=lambda x: x[0])
    return min_dist_info

def arc_to_arc_distance(arc1: GeomArc, arc2: GeomArc) -> Tuple[float, Point, Point]:
    distances = []

    dist1, point1 = point_to_arc_distance(arc1.start, arc2)
    distances.append((dist1, arc1.start, point1))
    
    dist2, point2 = point_to_arc_distance(arc1.end, arc2)
    distances.append((dist2, arc1.end, point2))
    
    dist3, point3 = point_to_arc_distance(arc2.start, arc1)
    distances.append((dist3, point3, arc2.start))
    
    dist4, point4 = point_to_arc_distance(arc2.end, arc1)
    distances.append((dist4, point4, arc2.end))
    
    min_dist_info = min(distances, key=lambda x: x[0])
    return min_dist_info

def convert_gerber_to_geometry(trace_line_list, trace_arc_list):
    converted_lines = []
    converted_arcs = []

    for gerber_line in trace_lines_list:
        start_x, start_y = gerber_line.start
        end_x, end_y = gerber_line.end

        start_point = Point(start_x, start_y)
        end_point = Point(end_x, end_y)

        converted_lines.append(GeomLine(start_point, end_point))

    for gerber_arc in trace_arc_list:
        center_x, center_y = gerber_arc.center
        start_x, start_y = gerber_arc.start
        end_x, end_y = gerber_arc.end
        radius = gerber_arc.radius

        center_point = Point(center_x, center_y)
        start_point = Point(start_x, start_y)
        end_point = Point(end_x, end_y)
        converted_arcs.append(GeomArc(center_point, start_point, end_point, radius))

    return converted_lines, converted_arcs

def check_trace_spacing(trace_lines_list, trace_arc_list, min_trace_spacing):
    print(f"\n{'='*60}")
    print("TRACE ANALYSIS")
    print(f"{'='*60}")

    lines, arcs = convert_gerber_to_geometry(trace_lines_list, trace_arc_list)

    all_distances = []
    violations = []

    print(f"Analyzing {len(lines)} lines and {len(arcs)} arcs...")
    print(f"Minimum required spacing: {min_trace_spacing*10000} mm")

    line_pairs_checked = 0
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            distance, point1, point2 = line_to_line_distance(lines[i], lines[j])
            if distance > 0:
                all_distances.append(distance)
                
            line_pairs_checked += 1

            if distance > 0 and distance < min_trace_spacing:
                violations.append({
                    'type' : 'Line-to-Line',
                    'index1' : i,
                    'index2' : j,
                    'distance' : distance,
                })

    line_arc_pairs_checked = 0
    for i, line in enumerate(lines):
        for j, arc in enumerate(arcs):
            distance, line_point, arc_point = line_to_arc_distance(line, arc)
            if distance > 0:
                all_distances.append(distance)

            line_arc_pairs_checked += 1

            if distance > 0 and distance < min_trace_spacing:
                violations.append({
                    'type' : 'Line-to-Arc',
                    'line_index' : i,
                    'arc_index' : j,
                    'distance' : distance,
                })

    arc_pairs_checked = 0
    for i in range(len(arcs)):
        for j in range(len(arcs)):
            distance, point1, point2 = arc_to_arc_distance(arcs[i], arcs[j])
            if distance > 0:
                all_distances.append(distance)

            arc_pairs_checked += 1

            if distance > 0 and distance < min_trace_spacing:
                violations.append({
                    'type' : 'Arc-to-Arc',
                    'index1' : i,
                    'index2' : j,
                    'distance' : distance
                })

    total_pairs = line_arc_pairs_checked + arc_pairs_checked + line_pairs_checked
    minimum_distance = min(all_distances) if all_distances else float('inf')

    # Report results
    print(f"\nPair Analysis Summary:")
    print(f"  Line-to-Line pairs: {line_pairs_checked}")
    print(f"  Line-to-Arc pairs: {line_arc_pairs_checked}")
    print(f"  Arc-to-Arc pairs: {arc_pairs_checked}")
    print(f"  Total pairs checked: {total_pairs}")
    
    print(f"\n{'='*40}")
    print(f"RESULTS")
    print(f"{'='*40}")
    print(f"Minimum distance found: {minimum_distance*10000:.6f} mm")
    print(f"Required minimum: {min_trace_spacing*10000} mm")
    
    if violations:
        print(f"\nSPACING VIOLATIONS FOUND: {len(violations)}")
        print(f"Pass rate: {((total_pairs - len(violations)) / total_pairs * 100):.1f}%")
        print(f"\n{'-'*60}")
        print("VIOLATION DETAILS:")
        print(f"{'-'*60}")
        
        for i, violation in enumerate(violations, 1):
            print(f"\nViolation #{i}: {violation['type']}")
            print(f"  Distance: {violation['distance']*10000:.6f} mm")
            print(f"  Required: {min_trace_spacing*10000} mm")
        
        print(f"\nPCB DESIGN NEEDS ATTENTION!")
        print(f"Consider increasing trace spacing or adjusting layout")
        return False, minimum_distance, violations
        
    else:
        print(f"\nALL TRACES PASS SPACING REQUIREMENTS!")
        print(f"Pass rate: 100.0%")
        return True, minimum_distance, []


def analyse_traces(gerber_file):
    trace_primitives = [p for p in gerber_file.primitives if isinstance(p, (Line, Arc))]

    for trace in trace_primitives:
        if isinstance(trace, Line):
            trace_lines_list.append(trace)
            
        elif isinstance(trace, Arc):
            trace_arc_list.append(trace)

    # Execute the spacing check
    print("\nStarting trace spacing analysis...")
    passes_spacing, min_dist_found, spacing_violations = check_trace_spacing(
        trace_lines_list, 
        trace_arc_list, 
        min_trace_spacing
    )

    # Final summary
    print(f"\n{'='*60}")
    print(f"FINAL SUMMARY")
    print(f"{'='*60}")
    print(f"Smallest spacing between any two traces: {min_dist_found*10000:.4f} mm")
    print(f"Minimum required spacing: {min_trace_spacing*10000} mm")
    print(f"Status: {'PASS' if passes_spacing else 'FAIL'}")

    if not passes_spacing:
        print(f"Violations: {len(spacing_violations)}")
        # print(f"Worst violation: {max(v['violation'] for v in spacing_violations):.6f} mm under requirement")

    print(f"Analysis complete!")

    _ = input("Press Enter to continue...")

def convert_drill_holes_to_geometry(gerber_file) -> List[DrillHole]:
    drill_holes = []
    try:
        for hit in gerber_file.hits:
            x, y = hit.position
            diameter = hit.tool.diameter if hasattr(hit.tool, 'diameter') else 0.0
            drill_holes.append(DrillHole(x, y, diameter))
    except Exception:
        for tool_id, tool in gerber_file.tools.items():
            for hit in tool.hits:
                x, y = hit.position
                diameter = tool.diameter
                drill_holes.append(DrillHole(x, y, diameter))
    
    return drill_holes

def check_drill_diameters(drill_holes):
    violations = []
    drill_diams = []
    for idx, h in enumerate(drill_holes):
        if h.diameter not in drill_diams:
            drill_diams.append(h.diameter)

        if h.diameter < min_drill_diameter or h.diameter > max_drill_diameter:
            violations.append(f"Hole {idx} at ({h.x:.3f},{h.y:.3f}): Diameter {h.diameter:.3f} mm (Bounds: {min_drill_diameter}-{max_drill_diameter} mm)")
    
    return violations, drill_diams

def check_drill_spacing(drill_holes):
    violations = []
    min_dist = float("inf")

    for i in range(len(drill_holes)):
        for j in range(i+1, len(drill_holes)):
            h1, h2 = drill_holes[i], drill_holes[j]
            center_dist = h1.position.distance_to(h2.position)
            edge_dist = center_dist - h1.diameter/2 - h2.diameter/2
            min_dist = min(min_dist, edge_dist)

            if edge_dist < min_drill_spacing:
                violations.append(
                    f"Holes {i} and {j} at ({h1.x:.3f},{h1.y:.3f}) - ({h2.x:.3f},{h2.y:.3f}): Edge dist {edge_dist:.3f} mm (< {min_drill_spacing} mm)"
                )

    return violations, min_dist

def analyse_drill_holes(gerber_file):
    
    drill_holes = convert_drill_holes_to_geometry(gerber_file)
    
    diameter_violations, drill_diams = check_drill_diameters(drill_holes)
    spacing_violations, min_dist = check_drill_spacing(drill_holes)
    
    print(f"\nAnalysed {len(drill_holes)} drill holes")
    print(f"\nDrill hole diameters: {drill_diams}")
    
    if diameter_violations:
        print(f"\nThe analyser found {len(diameter_violations)} drill diameter violations: ")
        for v in diameter_violations[:10]:
            print("   ", v)
    else:
        print(f"\nNo drill diameter violations found - all between {min_drill_diameter:.3f} and {max_drill_diameter:.3f}")

    if spacing_violations:
        print(f"\n{len(spacing_violations)} spacing violations found:")
        for v in spacing_violations[:10]:
            print("   ", v)
    else:
        print(f"\nNo drill spacing violations found - all more than {min_drill_spacing:.3f}mm")

    print(f"\nMinimum distance between two drill holes {min_dist:.3f}mm")


    _ = input("Press Enter to continue...")

if __name__=="__main__":
    while (True):
        print(
            f"\n{'='*60}" \
            "\nWelcome to python gerber analyser!" \
            f"\n{'='*60}" \
            "\nSelect an option:" \
            "\n1 - Analyse traces" \
            "\n2 - Analyse drill holes" \
            "\nType \"quit\" to exit programd"
        )

        menu_option_input = input("Option: ")
        required_file_type = ""

        if menu_option_input == "1":
            required_file_type = "traces"
        elif menu_option_input == "2":
            required_file_type = "drill holes"
        elif menu_option_input == "quit":
            break
        else:
            print("\nWrong option, enter correct option")
            continue

        file_path_input = ""
        while (True):
            file_path_input = input(f"Please enter absolute path to gerber file with {required_file_type}: ")

            if os.path.exists(file_path_input) and os.path.isfile(file_path_input):
                break
            else:
                print("\nDirectory or file doesn't exist, enter correct path or type \"q\" to go back")

        try:
            gerber_file = gerber.read(file_path_input)
        except Exception:
            print("Exception while trying to read gerber file. Please read README.md and follow instructions")
            break

        if menu_option_input == "1":
            analyse_traces(gerber_file)
        elif menu_option_input == "2":
            analyse_drill_holes(gerber_file)

    print(f"\n{'='*60}" \
            "\nThank you for using PGA!" \
            f"\n{'='*60}"
        )

    
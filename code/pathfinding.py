
import heapq
from settings import TILESIZE
from level import Tile
import pygame

class Node:
    def __init__(self, position, parent=None):
        self.position = position
        self.parent = parent
        self.g = 0  # Cost from start to current node
        self.h = 0  # Heuristic estimate to end
        self.f = 0  # Total cost (g + h)

    def __lt__(self, other):
        return self.f < other.f

def heuristic(a, b):
    # Manhattan distance
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def a_star(start, end, obstacle_sprites):
    """Calculate path using A* algorithm"""
    try:
        # Convert positions to grid coordinates
        start_grid = (max(0,(int(start[0] // TILESIZE))), max(0,int(start[1] // TILESIZE)))
        end_grid = (max(0,(int(end[0] // TILESIZE))), max(0,int(end[1] // TILESIZE)))
        
        # Validate inputs
        if not all(isinstance(x, int) for x in (*start_grid, *end_grid)):
            return None
        
        # Create start and end nodes
        start_node = Node(start_grid)
        end_node = Node(end_grid)
        
        # Initialize open and closed lists
        open_list = []
        closed_list = set()
        
        # Add start node
        heapq.heappush(open_list, start_node)
        
        # Possible movement directions (4-way movement)
        directions = [(0, -1), (1, 0), (0, 1), (-1, 0),
                    (-1, -1), (1, -1), (1, 1), (-1, 1)]
        
        while open_list:
            current_node = heapq.heappop(open_list)
            closed_list.add(current_node.position)
            
            # Found the goal
            if current_node.position == end_node.position:
                path = []
                current = current_node
                while current is not None:
                    # Convert back to pixel coordinates
                    path.append((current.position[0] * TILESIZE + TILESIZE//2, 
                                current.position[1] * TILESIZE + TILESIZE//2))
                    current = current.parent
                return path[::-1]  # Return reversed path
            
            # Generate children
            children = []
            for direction in directions:
                node_position = (current_node.position[0] + direction[0], 
                                current_node.position[1] + direction[1])
                
                # Create a rect for this grid position
                node_rect = pygame.Rect(
                    node_position[0] * TILESIZE,
                    node_position[1] * TILESIZE,
                    TILESIZE, TILESIZE
                )
                    
                # Check if walkable terrain
                walkable = True
                for sprite in obstacle_sprites:
                    if not hasattr(sprite, 'hitbox') and not isinstance(sprite, pygame.Rect):
                        continue  # Skip invalid obstacles
                        
                if not walkable:
                    continue
                    
                # Create new node
                new_node = Node(node_position, current_node)
                children.append(new_node)
                
            # Process children
            for child in children:
                if child.position in closed_list:
                    continue
                    
                # Calculate g, h, f values
                child.g = current_node.g + (1.4 if abs(direction[0]) + abs(direction[1]) == 2 else 1)
                child.h = heuristic(child.position, end_node.position)
                child.f = child.g + child.h
                
                # Check if child is already in open list with lower g
                in_open = False
                for open_node in open_list:
                    if child.position == open_node.position and child.g >= open_node.g:
                        in_open = True
                        break
                        
                if not in_open:
                    heapq.heappush(open_list, child)
    except Exception as e:
        print(f"Pathfinding error : {e}")
        return None
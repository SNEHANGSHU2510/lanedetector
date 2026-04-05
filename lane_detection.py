import cv2
import numpy as np
from collections import deque

class LaneDetector:
    def __init__(self):
        self.left_lane_x = deque(maxlen=5)
        self.right_lane_x = deque(maxlen=5)
        self.turn_history = deque(maxlen=10)  # Store last 10 turn decisions
        self.lane_center_history = deque(maxlen=10)
        self.last_stable_turn = "STRAIGHT"  # Track the last stable decision
        self.stability_counter = 0  # Counter to enforce stability
        self.stability_threshold = 3  # Need 3 frames of same direction to change
        
    def region_of_interest(self, edges, height, width):
        """Define region of interest - trapezoid shape for road ahead"""
        mask = np.zeros_like(edges)
        vertices = np.array([
            [0, height],
            [width * 0.4, height * 0.6],
            [width * 0.6, height * 0.6],
            [width, height]
        ], np.int32)
        cv2.fillPoly(mask, [vertices], 255)
        masked_image = cv2.bitwise_and(edges, mask)
        return masked_image
    
    def draw_lines(self, img, lines, color=(0, 255, 0), thickness=3):
        """Draw detected lines on image"""
        if lines is None:
            return
        for line in lines:
            x1, y1, x2, y2 = line
            cv2.line(img, (x1, y1), (x2, y2), color, thickness)
    
    def average_slope_intercept(self, lines, height, width):
        """
        Find average slope and intercept for lane lines
        """
        left_fit = []
        right_fit = []
        
        if lines is None:
            return None, None
        
        for line in lines:
            for x1, y1, x2, y2 in line:
                if x2 - x1 == 0:  # Avoid division by zero
                    continue
                slope = (y2 - y1) / (x2 - x1)
                intercept = y1 - slope * x1
                
                # Left lane lines have negative slope, right have positive
                if slope < -0.5:  # Left lane (steep negative slope)
                    left_fit.append((slope, intercept))
                elif slope > 0.5:  # Right lane (steep positive slope)
                    right_fit.append((slope, intercept))
        
        left_lane = None
        right_lane = None
        
        if left_fit:
            left_avg_slope = np.mean([x[0] for x in left_fit])
            left_avg_intercept = np.mean([x[1] for x in left_fit])
            left_lane = (left_avg_slope, left_avg_intercept)
        
        if right_fit:
            right_avg_slope = np.mean([x[0] for x in right_fit])
            right_avg_intercept = np.mean([x[1] for x in right_fit])
            right_lane = (right_avg_slope, right_avg_intercept)
        
        return left_lane, right_lane
    
    def make_coordinates(self, line_parameters, height):
        """
        Convert slope and intercept to pixel coordinates
        """
        if line_parameters is None:
            return None
        
        slope, intercept = line_parameters
        
        # Y coordinates from middle to bottom of image
        y1 = height
        y2 = int(height * 0.6)
        
        # Calculate X coordinates using: x = (y - intercept) / slope
        x1 = int((y1 - intercept) / slope)
        x2 = int((y2 - intercept) / slope)
        
        return [[x1, y1, x2, y2]]
    
    def stabilize_turn_direction(self, raw_turn, lane_center, center_x, confidence):
        """
        Stabilize turn direction to reduce flickering
        Uses hysteresis and history-based voting
        """
        # Only consider high-confidence detections for changing direction
        if confidence < 0.6 and len(self.turn_history) > 0:
            # Use previous direction if low confidence
            return self.last_stable_turn, confidence
        
        # Add raw turn to history
        self.turn_history.append(raw_turn)
        
        if lane_center is not None:
            self.lane_center_history.append(lane_center)
        
        # Use majority voting on recent history
        if len(self.turn_history) >= 3:
            recent_turns = list(self.turn_history)[-5:]  # Last 5 frames
            
            # Count occurrences
            left_count = recent_turns.count("TURN LEFT")
            right_count = recent_turns.count("TURN RIGHT")
            straight_count = recent_turns.count("STRAIGHT")
            
            # Determine stable direction (need at least 2/3 agreement)
            total = len(recent_turns)
            threshold = max(2, total // 2)
            
            if left_count >= threshold:
                new_stable_turn = "TURN LEFT"
            elif right_count >= threshold:
                new_stable_turn = "TURN RIGHT"
            else:
                new_stable_turn = "STRAIGHT"
            
            # Apply hysteresis - require confidence before switching
            if new_stable_turn != self.last_stable_turn:
                self.stability_counter += 1
                if self.stability_counter >= self.stability_threshold:
                    self.last_stable_turn = new_stable_turn
                    self.stability_counter = 0
            else:
                self.stability_counter = 0  # Reset counter if direction is same
        
        return self.last_stable_turn, confidence
    
    def process_frame(self, frame):
        """
        Complete lane detection pipeline
        """
        height, width = frame.shape[:2]
        center_x = width // 2
        
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Canny edge detection - adjusted thresholds for better sensitivity
        edges = cv2.Canny(blurred, 50, 150)
        
        # Apply region of interest
        cropped_edges = self.region_of_interest(edges, height, width)
        
        # Hough Line Transform to detect lines
        lines = cv2.HoughLinesP(
            cropped_edges,
            rho=2,
            theta=np.pi/180,
            threshold=50,
            minLineLength=40,
            maxLineGap=100
        )
        
        # Get lane lines
        left_lane, right_lane = self.average_slope_intercept(lines, height, width)
        
        # Convert to coordinates
        left_coords = self.make_coordinates(left_lane, height)
        right_coords = self.make_coordinates(right_lane, height)
        
        # Create output frame
        output_frame = frame.copy()
        lane_lines = []
        
        if left_coords:
            lane_lines.append(left_coords)
            self.draw_lines(output_frame, left_coords, color=(0, 255, 0), thickness=5)
        
        if right_coords:
            lane_lines.append(right_coords)
            self.draw_lines(output_frame, right_coords, color=(0, 255, 255), thickness=5)
        
        # Calculate turn direction
        turn_direction = "STRAIGHT"
        lane_center = None
        confidence = 0
        
        if left_coords and right_coords:
            # Get x positions of lane lines at bottom of image
            left_x = left_coords[0][0]
            right_x = right_coords[0][0]
            
            # Calculate center
            lane_center = (left_x + right_x) // 2
            confidence = 1.0
            
            # Draw lane center
            cv2.circle(output_frame, (lane_center, height - 50), 10, (255, 0, 0), -1)
            cv2.line(output_frame, (center_x, height), (lane_center, height - 50), (255, 0, 0), 3)
            
            # Determine turn direction
            deviation = lane_center - center_x
            threshold = 50
            
            if deviation < -threshold:
                turn_direction = "TURN LEFT"
            elif deviation > threshold:
                turn_direction = "TURN RIGHT"
            else:
                turn_direction = "STRAIGHT"
        elif left_coords or right_coords:
            # If only one lane detected
            confidence = 0.7
            if left_coords:
                lane_center = left_coords[0][0]
                turn_direction = "TURN RIGHT"
            else:
                lane_center = right_coords[0][0]
                turn_direction = "TURN LEFT"
        else:
            # No lanes detected
            confidence = 0
            turn_direction = "NO LANE"
        
        # Stabilize turn direction to reduce flickering
        stable_turn, stable_confidence = self.stabilize_turn_direction(
            turn_direction, lane_center, center_x, confidence
        )
        
        return output_frame, stable_turn, lane_center, stable_confidence

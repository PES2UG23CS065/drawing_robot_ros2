#!/usr/bin/env python3
import cv2
import numpy as np

def process_image(image_path, canvas_size=0.4):
    # Load image in grayscale
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(f"Error: Could not load image from {image_path}")
        return []

    # Resize to a manageable size
    img = cv2.resize(img, (200, 200))

    # Blur to reduce noise
    img = cv2.GaussianBlur(img, (5, 5), 0)

    # Detect edges
    edges = cv2.Canny(img, 50, 150)

    # Find contours
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Convert contours to XY robot coordinates
    waypoints = []
    for contour in contours:
        if len(contour) < 5:  # Skip very small contours
            continue
        contour_points = []
        for point in contour:
            px, py = point[0]
            # Normalize to robot range (-canvas_size/2 to +canvas_size/2)
            x = (px / 200.0 - 0.5) * canvas_size
            y = (py / 200.0 - 0.5) * canvas_size
            contour_points.append((x, y))
        waypoints.append(contour_points)

    print(f"Found {len(waypoints)} contours")
    for i, wp in enumerate(waypoints):
        print(f"  Contour {i+1}: {len(wp)} points")

    return waypoints

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print("Usage: python3 image_processor.py <image_path>")
    else:
        waypoints = process_image(sys.argv[1])

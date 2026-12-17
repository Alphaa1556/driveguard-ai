import numpy as np

# MediaPipe FaceMesh landmark indices for each eye, in this order:
# p1 = outer corner, p2/p3 = upper lid, p4 = inner corner, p5/p6 = lower lid
RIGHT_EYE = [33, 160, 158, 133, 153, 144]
LEFT_EYE = [362, 385, 387, 263, 373, 380]


def eye_aspect_ratio(points):
    """EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|). Falls toward 0 as the eye closes."""
    p1, p2, p3, p4, p5, p6 = points
    vertical = np.linalg.norm(p2 - p6) + np.linalg.norm(p3 - p5)
    horizontal = np.linalg.norm(p1 - p4)
    return vertical / (2.0 * horizontal)


def to_pixels(landmarks, indices, width, height):
    """Landmarks are 0-1 fractions of the image, so scale them to pixels first."""
    return np.array([[landmarks[i].x * width, landmarks[i].y * height]
                     for i in indices])


def average_ear(landmarks, width, height):
    right = eye_aspect_ratio(to_pixels(landmarks, RIGHT_EYE, width, height))
    left = eye_aspect_ratio(to_pixels(landmarks, LEFT_EYE, width, height))
    return (left + right) / 2.0
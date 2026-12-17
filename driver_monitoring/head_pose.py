# MediaPipe FaceMesh landmark indices
NOSE_TIP = 1
LEFT_CHEEK = 234    # leftmost edge of the face in the image
RIGHT_CHEEK = 454   # rightmost edge of the face in the image


def head_turn_ratio(landmarks):
    """Where the nose sits between the two cheeks, from 0 to 1.
    About 0.5 means facing the camera. Toward 0 or 1 means the head is turned."""
    left = landmarks[LEFT_CHEEK].x
    right = landmarks[RIGHT_CHEEK].x
    nose = landmarks[NOSE_TIP].x

    width = right - left
    if abs(width) < 1e-6:
        return None
    return (nose - left) / width
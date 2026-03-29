"""Cartoon and anime video filter — refactored from avatar_renderer.py."""

from __future__ import annotations

import cv2 as cv
import numpy as np


class FaceCartoonFilter:
    """Apply cartoon-style post-processing filters to a BGR frame."""

    @staticmethod
    def apply_cartoon_filter(frame: np.ndarray) -> np.ndarray:
        """Bilateral smooth + adaptive edge overlay for a cartoon look."""
        smooth = cv.bilateralFilter(frame, 15, 50, 50)
        gray   = cv.cvtColor(smooth, cv.COLOR_BGR2GRAY)
        blurred = cv.GaussianBlur(gray, (7, 7), 0)
        edges  = cv.adaptiveThreshold(
            blurred, 255,
            cv.ADAPTIVE_THRESH_MEAN_C, cv.THRESH_BINARY, 7, 7,
        )
        edges  = cv.cvtColor(edges, cv.COLOR_GRAY2BGR)
        cartoon = cv.bitwise_and(smooth, edges)
        return cv.addWeighted(cartoon, 0.8, smooth, 0.2, 0)

    @staticmethod
    def apply_anime_filter(frame: np.ndarray) -> np.ndarray:
        """K-means colour quantisation + edge enhancement for an anime look."""
        data    = np.float32(frame.reshape((-1, 3)))
        criteria = (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 20, 1.0)
        _, labels, centers = cv.kmeans(
            data, 8, None, criteria, 10, cv.KMEANS_RANDOM_CENTERS
        )
        centers    = np.uint8(centers)
        anime_data = centers[labels.flatten()]
        anime      = anime_data.reshape(frame.shape)

        gray  = cv.cvtColor(anime, cv.COLOR_BGR2GRAY)
        edges = cv.adaptiveThreshold(
            gray, 255,
            cv.ADAPTIVE_THRESH_MEAN_C, cv.THRESH_BINARY, 5, 5,
        )
        edges = cv.cvtColor(edges, cv.COLOR_GRAY2BGR)
        return cv.bitwise_and(anime, edges)

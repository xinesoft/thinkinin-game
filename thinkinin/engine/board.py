"""Blackboards of any size, stretched from the original landscape artwork."""

from __future__ import annotations

from functools import cache

import pygame

from .. import config
from . import assets

# Parts of common/board.png kept at their original size. The frame is about
# 24 px thick; the bottom slice also keeps the darker band along the lower edge.
SIDE = 40
TOP = 40
BOTTOM = 120


@cache
def board_surface(size: tuple[int, int]) -> pygame.Surface:
    """The blackboard image stretched to ``size`` without distorting its frame.

    Corners keep their original size, the edges stretch in one direction and
    the flat green middle stretches in both (a "nine-slice" scale).
    """
    source = assets.image(config.BOARD_IMAGE)
    src_w, src_h = source.get_size()
    width, height = size
    target = pygame.Surface(size, pygame.SRCALPHA)

    src_x = (0, SIDE, src_w - SIDE, src_w)
    src_y = (0, TOP, src_h - BOTTOM, src_h)
    dst_x = (0, SIDE, width - SIDE, width)
    dst_y = (0, TOP, height - BOTTOM, height)
    for row in range(3):
        for column in range(3):
            src = pygame.Rect(
                src_x[column],
                src_y[row],
                src_x[column + 1] - src_x[column],
                src_y[row + 1] - src_y[row],
            )
            dst = pygame.Rect(
                dst_x[column],
                dst_y[row],
                dst_x[column + 1] - dst_x[column],
                dst_y[row + 1] - dst_y[row],
            )
            piece = source.subsurface(src)
            if piece.get_size() != dst.size:
                piece = pygame.transform.smoothscale(piece, dst.size)
            target.blit(piece, dst)
    return target

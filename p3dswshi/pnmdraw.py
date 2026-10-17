"""Facility for common drawing operations involving PNMImage(s)."""



def draw_border(pnm_img, color):

    w, h = pnm_img.size

    set_xel = pnm_img.setXel

    r, g, b = color

    top = left = 0
    bottom, right = h-1, w-1

    for i in range(w):

        set_xel(i, top, r, g, b)
        set_xel(i, bottom, r, g, b)

    for i in range(h):

        set_xel(left, i, r, g, b)
        set_xel(right, i, r, g, b)

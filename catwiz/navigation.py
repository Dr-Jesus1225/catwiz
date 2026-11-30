"""Navigation signals shared by CatWiz menus."""


class BackToMenu(Exception):
    """Unwind the current workflow to its parent menu."""


def go_back():
    raise BackToMenu()

"""Articles and their variants."""


def children_of(article, articles):
    found = []
    for other in articles:
        if other["parent"] == article["number"]:
            found = found + [other]
    return found


def path_of(article, articles):
    names = [article["name"]]
    parent = article["parent"]
    while parent:
        for other in articles:
            if other["number"] == parent:
                names.insert(0, other["name"])
                parent = other["parent"]
                break
    return " / ".join(names)

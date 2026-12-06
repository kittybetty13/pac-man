
def remove_comments(s: str) -> str:
    """ Removes comments from a string
        it supports # 
    """
    s = '\n'.join(l for l in s.split("\n") if not l.strip().startswith("#"))
    return s


def parser(filepath: str):
    """ Prases config.json file to get the game config"""
    try:
        with open(filepath, "r") as f:
            content = f.read()
            print(content)
            content_w/_comments = remove_comments(content)
            
            # load using json
            # validate content (comparing supported keys and values types)
            # return dictionnary with game config
            
    except OSError as e:
        raise OSError(f"An I/O error: {e}")

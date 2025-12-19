class Session:
    def __init__(self):
        self.user_id = None
        self.username = None
        self.role = None

# single shared instance
session = Session()
import random

class GENERATEID():
    PREFIXES = {
        'teacher': 'TCH',
        'student': 'STD',
        'admin': 'ADM',
    }

    def __init__(self, role):
        self.role = role.lower() if role else ''
        self.prefix = self.PREFIXES.get(self.role, 'USER')
        self.unique_id = f"{random.randint(0, 9999999):07d}"

    def generate_id(self):
            return f"{self.prefix} - {self.unique_id}"
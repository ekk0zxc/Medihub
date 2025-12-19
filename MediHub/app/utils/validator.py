class Validator:
    @staticmethod
    def is_valid_password(password):
        # Check if password contains at least one uppercase letter, one lowercase letter, one digit, and one special character
        import re
        pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).+$'
        return bool(re.match(pattern, password))
    
    @staticmethod
    def is_valid_confirm_password(password, confirm_password):
        return password == confirm_password

    @staticmethod
    def is_valid_email(email):
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def is_valid_username(username):
        return len(username) >= 5
    
    @staticmethod
    def is_valid_name(name):
        return len(name.strip()) > 0
        
    @staticmethod
    def is_valid_birthday(birthday):
        # Simple check: should not be empty and should be in YYYY-MM-DD format
        import re
        pattern = r'^\d{4}-\d{2}-\d{2}$'
        return bool(re.match(pattern, birthday)) and len(birthday) == 10
        
    @staticmethod
    def is_valid_sex(sex):
        return sex.lower() in ['male', 'female', 'other']
        
    @staticmethod
    def is_valid_contact(contact):
        # Simple check: should contain only digits and optional spaces/parentheses
        import re
        pattern = r'^[\d\s\(\)\-]+$'
        cleaned = contact.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
        return bool(re.match(pattern, contact)) and len(cleaned) >= 10
        
    
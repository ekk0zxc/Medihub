from domain.user import User
from infrastructure.database import Database

class Patient(User) :
    def __init__(self, firstName, lastName, birthday, sex, contact, email, username, password) :
        super().__init__(username, password)
        self.__user_id = None
        self.__firstName = firstName
        self.__lastName = lastName
        self.__birthday = birthday
        self.__sex = sex
        self.__contact = contact
        self.__email = email

        self.__db = Database()

    def create(self) :
        try :
            self.__db.create_user(self._User__username, self._User__password)
        except Exception as e :
            print("Error creating user: " + str(e))
        self.__user_id = self.__db.get_user_id(self._User__username)
        try :
            self.__db.insert("INSERT INTO patients "
                "(user_id, first_name, last_name, birthday, sex, contact, email) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)", 
                (self.__user_id, self.__firstName, self.__lastName, self.__birthday, self.__sex, self.__contact, self.__email)
            )
        except Exception as e :
            print("Error creating patient: " + str(e))
        

    def update(self) :
        self.__db.update("UPDATE patients "
            "SET first_name = %s, last_name = %s, birthday = %s, sex = %s, contact = %s, email = %s "
            "WHERE user_id = %s", 
            (self.__firstName, self.__lastName, self.__birthday, self.__sex, self.__contact, self.__email, self.__user_id)
        )

    def delete(self) :
        self.__db.delete("DELETE FROM patients WHERE user_id = %s", (self.__user_id,))
        self.__db.delete("DELETE FROM users WHERE username = %s", (self._User__username,))
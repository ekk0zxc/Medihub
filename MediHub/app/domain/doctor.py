from domain.user import User
from infrastructure.database import Database

class Doctor(User) :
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
        self.__db.insert("INSERT INTO users "
            "(username, password) "
            "VALUES (%s, %s)", 
            (self._User__username, self._User__password)
        )
        self.__user_id = self.__db.get_user_id(self._User__username)
        self.__db.insert("INSERT INTO doctors "
            "(user_id, first_name, last_name, birthday, sex, contact, email) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)", 
            (self.__user_id, self.__firstName, self.__lastName, self.__birthday, self.__sex, self.__contact, self.__email)
        )
        self.__db.close()

    def update(self) :
        self.__db.update("UPDATE doctors "
            "SET first_name = %s, last_name = %s, birthday = %s, sex = %s, contact = %s, email = %s "
            "WHERE user_id = %s", 
            (self.__firstName, self.__lastName, self.__birthday, self.__sex, self.__contact, self.__email, self.__user_id)
        )
        self.__db.close()

    def delete(self) :
        self.__db.delete("DELETE FROM doctors WHERE user_id = %s", (self.__user_id,))
        self.__db.delete("DELETE FROM users WHERE username = %s", (self._User__username,))
        self.__db.close()
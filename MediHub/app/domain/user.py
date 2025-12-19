from abc import ABC, abstractmethod 
from infrastructure.database import Database

class User(ABC) :
    def __init__(self, username, password) :
        self.__username = username
        self.__password = password

        self.__db = Database()

    @abstractmethod
    def create(self) :
        pass

    @abstractmethod
    def update(self) :
        pass

    @abstractmethod
    def delete(self) :
        pass

    def is_username_exists(self, username) :
        return self.__db.is_username_exists(username)

    def is_user_exists(self, username, password) :
        return self.__db.is_user_exists(username, password)


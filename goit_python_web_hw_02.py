from collections import UserDict
from datetime import datetime, date, timedelta
import pickle
from abc import ABC, abstractmethod

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    def __init__(self, value):
        super().__init__(value)


class Phone(Field):
    def __init__(self, value):
        try:
            int(value)
            if len(value) != 10:
                raise ValueError
        except ValueError:
            raise ValueError('Некоректний номер, перевірте ще раз')
        super().__init__(value)

class Birthday(Field):
    def __init__(self, value):
        self.value = value
        try:
            self.value = datetime.strptime(self.value, '%d.%m.%Y')
        except ValueError:
            raise ValueError("Неправильний формат дати. Використовуйтє DD.MM.YYYY")
        super().__init__(value)




class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))
        return self.phones
    
    def find_phone(self, find_phone):
        for phone in self.phones:
            if phone.value == find_phone:
                return phone
        return None
  
    def remove_phone(self, phone_for_remove):
        self.phones.remove(self.find_phone(phone_for_remove))

    def edit_phone(self, old_phone, new_phone):
        if self.find_phone(old_phone):
            self.add_phone(new_phone)
            self.remove_phone(old_phone)
        else:
            raise ValueError('Некоректний номер, перевірте ще раз')
        
    def add_birthday(self, birthday):
        if self.birthday is not None:
            raise ValueError('День народження вже існує')
        self.birthday = Birthday(birthday)


 
    def __str__(self):
        return f"Ім\'я контакту: {self.name.value.capitalize()}. Телефони: {'; '.join(p.value for p in self.phones)}. День народження: {self.birthday.value if self.birthday else 'не вказано'}"

class AddressBook(UserDict):
    def __init__(self):
        super().__init__()


    def add_record(self, record_name):
        self.data[record_name.name.value] = record_name

    def find(self, user_name):
        return self.data.get(user_name)
  
    
    def delete(self, user_name):
        if user_name in self.data:
            del self.data[user_name]

    def get_upcoming_birthdays(self):
        self.upcoming_birthdays = []
        self.today = date.today()
        self.days = 7
        self.birthday_this_year = None
        self.days_ahead = 0

        for record in self.data.values():
            print(record)
            if record.birthday is None:
                continue
            self.birthday_this_year = datetime.strptime(record.birthday.value, '%d.%m.%Y').date()
            self.birthday_this_year = self.birthday_this_year.replace(year = self.today.year)
            self.weekday = self.birthday_this_year.weekday()

            # Перевірка чи пройшов вже день народження, якщо так - переносить дату на один рік вперед
            if self.birthday_this_year < self.today:
                self.birthday_this_year = self.birthday_this_year.replace(year = self.today.year + 1)

            
            

            self.diff_days = (self.birthday_this_year - self.today).days

            # Якщо день народження припадає на наближчі 7 днів, то від додається в словник
            if 0 <= self.diff_days <= self.days:
                # Перевірка чи припадає день народження на вихідні 
                if self.weekday == 5:
                    self.birthday_this_year += timedelta(days = 2)
                elif self.weekday == 6:
                    self.birthday_this_year += timedelta(days = 1)
                self.upcoming_birthdays.append({
                    'name': record.name.value,
                    'birthday_this_year': self.birthday_this_year.strftime('%d.%m.%Y')
                })
        return self.upcoming_birthdays


    def __str__(self):
        result = ''
        for record in self.data.values():
          result += f'Ім\'я контакту: {record.name.value.capitalize()}. Телефони: {', '.join(p.value for p in record.phones)}. День народження: {record.birthday.value if record.birthday else 'не вказано'}\n'
        return result

def save_data(book, filename="addressbook.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def load_data(filename="addressbook.pkl"):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except (FileNotFoundError, EOFError):
        return AddressBook()


#------------------- BOT --------------------#

class BaseView(ABC):

    @abstractmethod
    def show_message(self, message):
        pass

    @abstractmethod
    def show_help(self):
        pass

    @abstractmethod
    def show_contact(self, record):
        pass

    @abstractmethod
    def show_contacts(self, book):
        pass

    @abstractmethod
    def show_birthdays(self, birthdays):
        pass

    @abstractmethod
    def show_unknown(self):
        pass

    @abstractmethod
    def show_goodbye(self):
        pass

    @abstractmethod
    def show_hello(self):
        pass

class ConsoleView(BaseView):
    def show_message(self, message):
        print(message)

    def show_help(self):
        print(
            "\nДоступні команди:\n"
            "hello\n"
            "help\n"
            "exit | close\n"
            "add <ім'я> <телефон>\n"
            "change <ім'я> <старий> <новий>\n"
            "phone <ім'я>\n"
            "all\n"
            "delete <ім'я>\n"
            "add-birthday <ім'я> <ДД.ММ.РРРР>\n"
            "show-birthday <ім'я>\n"
            "birthdays\n"
        )

    def show_contact(self, record):
        if record is None:
            print('Контакт не знайдено')
            return
        phones = ', '.join(p.value for p in record.phones)
        birthday = record.birthday.value if record.birthday else 'не вказано'
        print(f'Ім\'я контакту: {record.name.value.capitalize()}. Номер контакту: {phones}. День народження: {birthday}')

    def show_contacts(self, book: AddressBook):
        if not book:
            print('Список контактів порожній')
        for record in book.values():
            self.show_contact(record)

    def show_birthdays(self, birthdays):
        if not birthdays:
            print("Найближчим часом днів народження немає")
            return
        for item in birthdays:
            print(
                f"Не забудьте привітати "
                f"{item['name'].capitalize()} "
                f"{item['birthday_this_year']}!"
            )

    def show_unknown(self):
        print("Невідома команда. Введіть 'help' для списку доступних команд.")

    def show_goodbye(self):
        print('Вихід з програми. До побачення!')

    def show_hello(self):
        print("Привіт! Як я можу вам допомогти?")

# Обробка помилок
def error_msg(error_message = None):
    def error_input(func):
        def inner(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except ValueError:
                return error_message
            except IndexError:
                return 'Ім\'я контакту не знайдено.'
            except KeyError:
                return 'Контакт не знайдено.'
            except AttributeError:
                return 'Дані відсутні. Перевірьте коректність введення'
        return inner
    return error_input

# Розбір вхідних даних
@error_msg()
def parse_input(user_input):
    if not user_input.strip():
        return None, []
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args

# Додавання контакту
@error_msg(error_message = 'Введіть ім\'я та номер телефону, який має бути 10 цифр')
def add_contacts(args, book: AddressBook):
    name, phone, *_ = args
    name = str(name.lower())
    record = book.find(name)
    message = f'Контакт {name.capitalize()} оновлено'
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = f'Контакт {name.capitalize()} додано'
    if phone:
        record.add_phone(phone)
    return message


# Зміна контакту
@error_msg(error_message = 'Номер телефону має бути 10 цифр')
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone = args
    name = str(name.lower())
    record = book.find(name)
    message = f'Номер контакту {name.capitalize()} оновлено'
    if record is None:
        raise IndexError
    elif len(new_phone) != 10:
        raise ValueError
    else:
        record.edit_phone(old_phone, new_phone)
    return message

# Пошук контакту
@error_msg()
def search_contact(args, book: AddressBook):
    name = args[0]
    name = str(name.lower())
    record = book.find(name)
    return record

# Список контактів
@error_msg()
def all_contacts(book: AddressBook):
    if book:
        return book
    else:
        return "Список контактів порожній."
    
@error_msg()
def remove_contact(args, book: AddressBook):
    name = args[0]
    book.delete(name)
    return f'Контакт {name.capitalize()} успішно видалено'

@error_msg(error_message = 'Введіть ім\'я та день народження в форматі ДД.ММ.РРРР або день народження записаний')
def add_birthday(args, book: AddressBook):
    name, birthday = args
    name = str(name.lower())
    record = book.find(name)
    record.add_birthday(birthday)
    return f'День народження успішно доданий'

@error_msg()
def show_birthday(args, book: AddressBook):
    name = args[0]
    name = str(name.lower())
    record = book.find(name) 
    return f'У контакта {name.capitalize()} день народження: {record.birthday.value if record.birthday else 'не вказано'}'

# @error_msg()
# def birthdays(book: AddressBook):
#     birthdays = book.get_upcoming_birthdays()
#     message = 'Найближчим часом днів народження немає'
#     if birthdays:
#         message = ''
#         for birthday in birthdays:
#                 message += f'Не забудьте привітати {birthday['name'].capitalize()} з днем народження {birthday['birthday_this_year']}!\n'
#     return message


# Головна функція бота
def main():
    print("Вас вітає помічник бот!")
    book = load_data()
    view = ConsoleView()
    while True:
        user_input = input("Введіть команду: ")
        command, *args = parse_input(user_input)
        if command is None:
            print('Введіть команду або help')
            continue
        match command:
            case "exit":
                view.show_goodbye()
                save_data(book)
                break
            case "close":
                view.show_goodbye()
                save_data(book)
                break
            case 'hello':
                view.show_hello()
            case 'help':
                view.show_help()
            case 'add':
                view.show_message(add_contacts(args, book))
            case 'change':
                view.show_message(change_contact(args, book))
            case 'phone':
                view.show_contact(search_contact(args, book))
            case 'all':
                view.show_contacts(book)
            case 'delete':
                view.show_message(remove_contact(args, book))
            case 'add-birthday':
                view.show_message(add_birthday(args, book))
            case 'show-birthday':
                view.show_message(show_birthday(args, book))
            case 'birthdays':
                view.show_birthdays(book.get_upcoming_birthdays())
            case _:
                view.show_unknown()


if __name__ == "__main__":
    main()
# Importing Required Package:
import bcrypt

# Password Hashing (Example "Here'sJ0hnny!"):
passw = "Here'sJ0hnny!"
hashed = bcrypt.hashpw(passw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

# Result:
print(hashed)


# PASSWORD FOR Johnwait ACCOUNT:
#------------------------------------------------------------------------
# Here'sJ0hnny!
# $2b$12$5SQP3Qy7gC1fk8FoHlXFkuKbznHYztzfLXMhLytSIOG6irMlhm44W


# PASSWORD FOR Kamwait ACCOUNT:
#------------------------------------------------------------------------
# Alicewonder@2447
# $2b$12$0K99NqyVl5o.FxVA2TWnZuSE5/1.Ey6EWka0H8Qgtw7LHsWGiImeG
# Importing FastAPI and Data Structure Models:
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi import FastAPI, Depends, Request, Form, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from typing import List, Dict

# Importing Hashlib and Over-Riding Its Default Protocol:
import hashlib

## Assigning the Hashlib version
_old_md5 = hashlib.md5

## Solving The Haslib Issue:
def _md5_patch(*args, **kwargs):
    kwargs.pop("usedforsecurity", None)
    return _old_md5(*args, **kwargs)

hashlib.md5 = _md5_patch

## Importing ReportLab (The PDF Reader):
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import bcrypt

## Importing SQLAlchemy For Connection With MySQL DB.
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, select, func
from sqlalchemy.orm import sessionmaker, declarative_base, Session, relationship
from sqlalchemy.exc import IntegrityError

## Importing Pathing, Time, & Security Modules: 
from datetime import datetime, timedelta
from pathlib import Path
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from starlette.middleware.sessions import SessionMiddleware
import os
from urllib.parse import quote_plus

# Creating FastAPI & Linking Pages:
app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/static/Images", StaticFiles(directory="static/Images"), name="Images")
## Creating Default File Path:
base_dir = Path(__file__).resolve().parent

# Creating Middleware Session For Security Functionality:
app.add_middleware(SessionMiddleware, secret_key="super-secret-session-key")

# Establishing A Secure Connection With The MySQL Database:
## Automatically detect if running inside Docker
DB_HOST = os.getenv("DB_HOST", "localhost") 
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Afrikaans@2447")  
DB_NAME = os.getenv("DB_NAME", "mydb")
DB_PORT = os.getenv("DB_PORT", "3306")

## Safely encode special characters in password
password = quote_plus(DB_PASSWORD)

engine = create_engine(f"mysql+pymysql://{DB_USER}:{password}@{DB_HOST}:{DB_PORT}/{DB_NAME}", echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Adding Encryption & Token Features:
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Defining Functions:
## Password Verification & Hashed Password:
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

## Ensuring That User Has A Session Throughout The Entire Website:
def require_login(request: Request):
    if "user" not in request.session:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, headers={"Location": "/"})
    return request.session["user"]

# Declaring Database Tables:
Base = declarative_base()

## Staff Table (Employee Info, Tracking, & Security Measure):
class Staff(Base):
    ### Defining Table's Name:
    __tablename__ = "Staff"
    ### Defining The Fields:
    StaffID = Column(Integer, primary_key=True, index=True)
    FullName = Column(String(45))
    Role = Column(String(45))
    Username = Column(String(45))
    Password = Column(String(100))
    FailedAttempts = Column(Integer)
    LockedUntil = Column(DateTime)

## OrderItems Table (Acts As Bridge For The Other Two Tables):
class OrderItems(Base):
    ### Defining Table's Name:
    __tablename__ = "OrderItems"
    ### Defining The Fields:
    ItemID = Column(Integer, primary_key=True, index=True)
    Quantity = Column(Integer)
    Orders_OrderID = Column(Integer, ForeignKey("Orders.OrderID"))
    Menu_ProductID = Column(Integer, ForeignKey("Menu.ProductID"))

## Menu Table:
class Menu(Base):
    ### Defining Table's Name:
    __tablename__ = "Menu"
    ### Defining The Fields:
    ProductID = Column(Integer, primary_key=True, index=True)
    Name = Column(String(75))
    Description = Column(String(150))
    Price = Column(Integer)


class Orders(Base):
    ### Defining Table's Name:
    __tablename__ = "Orders"
    ### Defining The Fields:
    OrderID = Column(Integer, primary_key=True, index=True)
    Time = Column(DateTime)
    TableNumber = Column(Integer)
    TotalPrice = Column(Integer)
    Staff_StaffID = Column(Integer, ForeignKey("Staff.StaffID"), nullable=False)

# Creating Session Allowing The Program To Interact With the Database:
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Login Page:
## Login Display Page (Default Page):
@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    ### Returning Login Page:
    return templates.TemplateResponse("login.html", {"request": request, "error": None})

## Login Processing:
@app.post("/login", response_class=HTMLResponse)
### Function Parameters Are Details From The Web Page:
def login(request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)):

    ### Searches To See If Username Exists:
    staff = db.execute(select(Staff).where(Staff.Username == username)).scalar_one_or_none()

    ### Returning An Error If Username Does Not Exist:
    if not staff:
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid username"})
    
    ### Checking To See If The Person Is Locked Out Or Not By Comparing Times:
    current_time = datetime.now()
    if staff.LockedUntil and staff.LockedUntil > current_time:
        #### Returning Information That the User is Locked Out:
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": f"Account locked until {staff.LockedUntil}"}
        )

    ### When The Password Is Valid:
    if verify_password(password, staff.Password):
        #### Resetting Values & Redirecting:
        staff.FailedAttempts = 0
        staff.LockedUntil = None
        request.session["user"] = staff.StaffID
        db.commit()
        return RedirectResponse(url="/home", status_code=303)
    else:
    ### When The Opposite Is True:
        staff.FailedAttempts += 1
        #### If Failed Attempts Exceed 3 (Python counts 0, so limit is set to 2)
        if staff.FailedAttempts >= 2:
            staff.LockedUntil = datetime.now() + timedelta(minutes=5)
        db.commit()
        #### Tells User That The Password Is Incorrect:
        return templates.TemplateResponse("login.html", {"request": request, "error": "Incorrect password"})

# Default Homepage Which Allwows the User To Access the Other Programs: 
@app.get("/home", response_class=HTMLResponse)
def home_page(request: Request):
    ## Checks To See If The User Is Logged In:
    if "user" not in request.session:
        ### Redirects The User Back If Not:
        return RedirectResponse(url="/", status_code=303)
    ## Returning Homepage (Navigation Is Handled In The HTML Files):
    return templates.TemplateResponse("home.html", {"request": request,"session": dict(request.session)})

# Menu:
## Presenting the Menu:
@app.get("/menu", response_class=HTMLResponse)
def menu_page(request: Request, db: Session = Depends(get_db)):
    ### Checking To See If User Is Logged In Or Not:
    if "user" not in request.session:
        return RedirectResponse(url="/", status_code=303)
    ### Retrieving All Current Products:
    menu_items = db.execute(select(Menu)).scalars().all()
    ### Returning Menu Page + Items:
    return templates.TemplateResponse("menu.html", {"request": request, "menu_items": menu_items})

## Displaying The Edit Product Page:
@app.get("/menu/edit/{product_id}", response_class=HTMLResponse)
### Establishing Connection & Getting Info From the Menu HTML Page:
def edit_item_page(request: Request, product_id: int, db: Session = Depends(get_db)):
    ### Checking To See If User Is Logged In Or Not:
    if "user" not in request.session:
        return RedirectResponse(url="/", status_code=303)
    else:
        ### Selecting Every Field For That Item:
        item = db.execute(
            select(Menu).where(Menu.ProductID == product_id)
        ).scalar_one_or_none()
        ### Checking If Item Does Not Exist (Which Is Unlikely):
        if not item:
            return templates.TemplateResponse(
                "menu.html",
                {"request": request, "error": "Item not found"}
            )
        ### If Successful, Returns edit_item.html + Item:
        return templates.TemplateResponse(
            "edit_item.html",
            {"request": request, "item": item}
        )

## Editing The Menu Item (Webpage Based on ProductID):
@app.post("/menu/edit/{product_id}", response_class=HTMLResponse)
### Defining Variables Based From Web Input:
def update_item(
    request: Request,
    product_id: int,
    name: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    db: Session = Depends(get_db),
):
    ### User Validation ChecK:
    if "user" not in request.session:
        return RedirectResponse(url="/", status_code=303)
    
    ### Selecting The Product:
    item = db.execute(
        select(Menu).where(Menu.ProductID == product_id)
    ).scalar_one_or_none()
    ### If Product Does Not Exist:
    if not item:
        return templates.TemplateResponse(
            "menu.html",
            {"request": request, "error": "Item not found"}
        )

    ### Updating DB Values With New Values:
    item.Name = name
    item.Description = description
    item.Price = price
    db.commit()

    ### Redirect Back To Main Page:
    menu_items = db.execute(select(Menu)).scalars().all()
    return templates.TemplateResponse(
        "menu.html",
        {"request": request, "menu_items": menu_items, "success": "Item updated successfully"}
    )

## Deleting An Item (Does Not Get a Seperate Page):
@app.post("/menu/delete/{product_id}", response_class=HTMLResponse)
def delete_item(
    product_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    ### User Validation ChecK:
    if "user" not in request.session:
        return RedirectResponse(url="/", status_code=303)
    
    ### Selecting Product
    item = db.execute(select(Menu).where(Menu.ProductID == product_id)).scalar_one_or_none()

    ### If Product Does Not Exist:
    if not item:
        menu_items = db.execute(select(Menu)).scalars().all()
        return templates.TemplateResponse(
            "menu.html",
            {"request": request, "menu_items": menu_items, "error": "Item not found."}
        )

    ### Trying To Delete Item:
    try:
        #### Deleting Product:
        db.delete(item)
        db.commit()
        success = "Item deleted successfully"
    ### Unable to Delete Item (Due to Errors):
    except IntegrityError:
        db.rollback()
        success = None
        error = "Cannot delete: this product is already used in orders."

    ### Redirecting Back To the Menu Page
    menu_items = db.execute(select(Menu)).scalars().all()
    return templates.TemplateResponse(
        "menu.html",
        {
            "request": request,
            "menu_items": menu_items,
            "success": success,
            "error": error if not success else None,
        }
    )

## Displaying Add Item Page:
@app.get("/menu/add", response_class=HTMLResponse)
def add_item_page(request: Request):
    ### Checking To See Whether User Has Logged In Or Not:
    if "user" not in request.session:
        return RedirectResponse(url="/", status_code=303)
    else:
        ### Returning add_item.html
        return templates.TemplateResponse("add_item.html", {"request": request})

## Adding Item:
@app.post("/menu/add", response_class=HTMLResponse)
### Defining Variables:
def add_item(
    request: Request,
    name: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    db: Session = Depends(get_db),
):
    ### User Validation ChecK:
    if "user" not in request.session:
        return RedirectResponse(url="/", status_code=303)
    
    ### Implementing New Variables Into DB: 
    new_item = Menu(Name=name,Description=description,Price=price)
    db.add(new_item)
    db.commit()

    ### Redirecting Back To the Menu:
    menu_items = db.execute(select(Menu)).scalars().all()
    return templates.TemplateResponse(
        "menu.html",
        {"request": request, "menu_items": menu_items, "success": "Item added successfully"}
    )

# Orders:
## Displaying Orders Page:
@app.get("/order", response_class=HTMLResponse)
def order_page(request: Request, db: Session = Depends(get_db)):
    ### Checking To See Whether User's Session Is Valid:
    if "user" not in request.session:
        return RedirectResponse(url="/")
    else:
        ### Returning Both order.html And Menu Items:
        menu_items = db.execute(select(Menu)).scalars().all()
        return templates.TemplateResponse("order.html", {"request": request, "menu_items": menu_items})

## Processing Orders:
@app.post("/order/select", response_class=HTMLResponse)
### Selecting Orders List:
async def process_order(
        request: Request, 
        order_items: List[int] = Form(...),
        db: Session = Depends(get_db)
    ):
    ### User Validation ChecK:
    if "user" not in request.session:
        return RedirectResponse(url="/", status_code=303)
    
    ### Section To Handle Multiple Items:
    form = await request.form()
    table_number = form.get("table_number")

    quantities: Dict[int, int] = {}
    for product_id in order_items:
        qty_key = f"quantity_{product_id}"
        quantities[product_id] = int(form.get(qty_key, 1))

    ### Quering Database To Calculate The Total:
    menu_items = db.query(Menu).filter(Menu.ProductID.in_(order_items)).all()
    total = sum(item.Price for item in menu_items)
    ### Adding A New Order To The DB:
    key_date = datetime.now()
    new_order = Orders(Time=key_date,TableNumber=table_number,TotalPrice=total,Staff_StaffID=request.session["user"])
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    ### Adding Used Products To The OrderItem Table:
    for product_id, qty in quantities.items():
        order_item = OrderItems(Quantity=qty, Menu_ProductID=product_id, Orders_OrderID=new_order.OrderID)
        db.add(order_item)
    db.commit()
    ### Redirecting The User Back Home
    return templates.TemplateResponse("home.html",{"request": request})

# Reports:
## Displaying Report Options:
@app.get("/report", response_class=HTMLResponse)
def report_page(request: Request):
    ### Checking To See If User Logged In:
    if "user" not in request.session:
        return RedirectResponse(url="/")
    ### Scanning Defualt Directory For PDFs:
    pdf_files = [f.name for f in base_dir.glob("*.pdf")]
    ### Returning Both PDFs List & Report.html:
    return templates.TemplateResponse("report.html",{"request": request, "pdf_files": pdf_files})

## Displaying All Staff:
@app.get("/view_staff", response_class=HTMLResponse)
def view_staff_page(request: Request, db: Session = Depends(get_db)):
    ### Checking To See If User Is Logged In Or Not:
    if "user" not in request.session:
        return RedirectResponse(url="/", status_code=303)
    ### Retrieving All Current Products:
    staff_members = db.execute(select(Staff)).scalars().all()
    ### Returning Menu Page + Items:
    return templates.TemplateResponse("view_staff.html", {"request": request, "staff_members": staff_members})

## Generating A Report:
@app.get("/report_generate", response_class=HTMLResponse)
def generate(request: Request, db: Session = Depends(get_db)):
    ### Checking To See If User Logged In:
    if "user" not in request.session:
        return RedirectResponse(url="/")
    ### Defining Variables:
    total_orders = 0
    complete_price = 0
    date_range = datetime.now() - timedelta(days=7)
    ### Quering Databases For Information & Setting Values:
    menu_items = db.execute(select(Menu)).scalars().all()
    all_order_items = db.execute(select(OrderItems).join(Orders)).scalars().all()
    all_orders = db.execute(select(Orders).where(Orders.Time >= date_range)).scalars().all()
    ### Adding All Order Revenue Together:
    for item in all_orders:
        total_orders += 1
    complete_price = db.query(func.sum(Orders.TotalPrice)).where(Orders.Time >= date_range).scalar()
    ### Returning both report_generate.html and all the values:
    return templates.TemplateResponse(   
        "report_generate.html",
        {"request": request, "menu_items": menu_items, "all_orders": all_orders, "total_orders": total_orders, "complete_price": complete_price,"all_order_items": all_order_items})

## Creating A PDF Report:
@app.post("/report_generate/compile", response_class=HTMLResponse)
def generate_new(request: Request, db: Session = Depends(get_db)):
    ### User Validation ChecK:
    if "user" not in request.session:
        return RedirectResponse(url="/", status_code=303)
    
    ### Declraing Variables:
    total_orders = 0
    complete_price = 0
    unique_file_id = 0
    date_range = datetime.now() - timedelta(days=7)
    #### Creating Needed Lists:
    date_range_l = [date_range.year,date_range.month,date_range.day]
    menu_data = [['Product ID', 'Name', 'Price']]
    order_data = [['Order ID','Time','Table Number','Total Price','Staff ID']]
    bridge_data = [['OrderItemID','Quantity','Orders_OrderID','Menu_ProductID']]
    ### Querying DB Values:
    menu_items = db.execute(select(Menu)).scalars().all()
    all_order_items = db.execute(select(OrderItems).join(Orders)).scalars().all()
    all_orders = db.execute(select(Orders).where(Orders.Time >= date_range)).scalars().all()
    for item in all_orders:
        total_orders += 1
    complete_price = db.query(func.sum(Orders.TotalPrice)).where(Orders.Time >= date_range).scalar()
    complete_price = str(complete_price)
    total_orders = str(total_orders)
    ### Preparing Data For Presentation:
    text1 = f'There has been {total_orders} orders in the past 7 days,'
    text2 = f'which has earned a total of R{complete_price}'
    for thing in menu_items:
        menu_data.append([thing.ProductID, thing.Name, thing.Price])
    for cosa in all_orders:
        order_data.append([cosa.OrderID, cosa.Time, cosa.TableNumber,cosa.TotalPrice, cosa.Staff_StaffID])
    for dinges in all_order_items:
        bridge_data.append([dinges.ItemID, dinges.Quantity, dinges.Orders_OrderID, dinges.Menu_ProductID])
        unique_file_id += dinges.ItemID

    ### Creating The PDF:
    fileName = f"Report_{unique_file_id}.pdf"
    doc = SimpleDocTemplate(fileName, pagesize=A4)
    styles = getSampleStyleSheet()
    flowables = []

    ### Creating The Title:
    flowables.append(Paragraph(f"Report No. {unique_file_id}", styles["Title"]))
    flowables.append(Paragraph(f"Events Between Now and {date_range_l[0]}/{date_range_l[1]}/{date_range_l[2]}", styles["Heading2"]))
    flowables.append(Spacer(1, 12))

    ### Creating The First Text
    flowables.append(Paragraph(text1, styles["Normal"]))
    flowables.append(Paragraph(text2, styles["Normal"]))
    flowables.append(Spacer(1, 24))

    ### Table Full Of Products (Menu):
    menu_table = Table(menu_data, colWidths=[2.5*inch, 2.75*inch, 2*inch])
    menu_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    flowables.append(menu_table)
    flowables.append(Spacer(1, 24))

    ### Table Full of Orders (Orders):
    order_table = Table(order_data, colWidths=[1.25*inch, 2*inch, 1.25*inch, 1.5*inch, 1.25*inch])
    order_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    flowables.append(order_table)
    flowables.append(Spacer(1, 24))

    ### Displaying Info From OrderItems Using A FOR Loop:
    for i in range(len(all_order_items)+1):
        #### Skipping Initial Section:
        if i == 0:
            pass
        else:
            #### Displaying Data In A Readable Format:
            text3 = f"For Order No. {bridge_data[i][2]}, Product No. {bridge_data[i][3]} was ordered exactly {bridge_data[i][1]} times in that single instance."
            flowables.append(Paragraph(text3, styles["Normal"]))

    ### Building The Document and Redirecting User:
    doc.build(flowables)
    return templates.TemplateResponse("report.html",{"request": request})

## Opening A Report (Page Unique To File):
@app.get("/report/pdf/{file_name}", response_class=HTMLResponse)
def get_pdf(file_name: str, request: Request):
    ### Creaitng A Full Filepath;
    pdf_path = base_dir / file_name
    ### Checking User Login:
    if "user" not in request.session:
        return RedirectResponse(url="/")
    ### If No Such File Exists (Unlikely):
    if not pdf_path.exists():
        return templates.TemplateResponse("home.html",{"request": request})  
    
    ### Opening The File:
    return FileResponse(file_name, media_type="application/pdf", headers={"Content-Disposition": f'inline; filename="{file_name}"'})

# Defining DB Relationships (Could Not Be Placed With Tables Due To Errors):
## Staff & Orders:
Staff.orders = relationship("Orders", back_populates="staff")
Orders.staff = relationship("Staff", back_populates="orders")

## Orders & OrderItems:
Orders.order_items = relationship("OrderItems", back_populates="order")
OrderItems.order = relationship("Orders", back_populates="order_items")

## Menu & OrderItems:
Menu.order_items = relationship("OrderItems", back_populates="menu_item")
OrderItems.menu_item = relationship("Menu", back_populates="order_items")
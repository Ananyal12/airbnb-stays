"""FastAPI service for the stays demo. Data is persisted in SQLite."""
from datetime import date
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import Boolean, Date, Float, ForeignKey, Integer, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

engine = create_engine("sqlite:///./stays.db", connect_args={"check_same_thread": False})
Session = sessionmaker(engine, expire_on_commit=False)
class Base(DeclarativeBase): pass
class Listing(Base):
    __tablename__ = "listings"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(180))
    location: Mapped[str] = mapped_column(String(140))
    country: Mapped[str] = mapped_column(String(80), default="")
    category: Mapped[str] = mapped_column(String(60), default="All")
    price: Mapped[float] = mapped_column(Float)
    rating: Mapped[float] = mapped_column(Float, default=5)
    reviews: Mapped[int] = mapped_column(Integer, default=0)
    host: Mapped[str] = mapped_column(String(100), default="You")
    superhost: Mapped[bool] = mapped_column(Boolean, default=False)
    guests: Mapped[int] = mapped_column(Integer, default=2)
    beds: Mapped[int] = mapped_column(Integer, default=1)
    baths: Mapped[int] = mapped_column(Integer, default=1)
    description: Mapped[str] = mapped_column(Text, default="")
    images: Mapped[str] = mapped_column(Text, default="")
    amenities: Mapped[str] = mapped_column(Text, default="Wifi,Kitchen")
    bookings: Mapped[list["Booking"]] = relationship(back_populates="listing", cascade="all, delete-orphan")
class Booking(Base):
    __tablename__ = "bookings"
    id: Mapped[int] = mapped_column(primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("listings.id", ondelete="CASCADE"), index=True)
    guest_name: Mapped[str] = mapped_column(String(120))
    checkin: Mapped[date] = mapped_column(Date)
    checkout: Mapped[date] = mapped_column(Date)
    guests: Mapped[int] = mapped_column(Integer)
    total: Mapped[float] = mapped_column(Float)
    listing: Mapped[Listing] = relationship(back_populates="bookings")
Base.metadata.create_all(engine)
def seed_demo_data():
    """Create a small, browsable catalog the first time the API starts."""
    samples = [
        ("Oceanfront villa with a private pool","Uluwatu, Bali","Indonesia","Amazing views",184,4.98,128,"Made",True,6,3,2,"coast"),
        ("The A-frame cabin in the woods","Blue Ridge, Georgia","United States","Cabins",149,4.96,206,"Olivia",True,4,2,1,"cabin"),
        ("A designer loft in the heart of the city","Brooklyn, New York","United States","Design",238,4.91,84,"Jordan",False,2,1,1,"city"),
        ("Casa Mar — toes in the sand","Tulum, Quintana Roo","Mexico","Beachfront",276,4.95,167,"Lucía",True,5,2,2,"tropical"),
        ("Modernist home with a mountain view","Joshua Tree, California","United States","Amazing views",321,4.99,93,"Sam",True,4,2,2,"home"),
        ("A quiet cottage beside the forest","Sintra, Lisbon","Portugal","Countryside",132,4.88,119,"Inês",False,3,2,1,"forest"),
        ("Palm House — a tropical escape","Canggu, Bali","Indonesia","Amazing pools",205,4.97,146,"Ayu",True,4,2,2,"tropical"),
        ("A light-filled apartment near the park","Copenhagen, Denmark","Denmark","Design",176,4.92,71,"Freja",True,2,1,1,"city"),
        ("The lookout — a glass cabin by the lake","Lake Placid, New York","United States","Cabins",228,4.94,102,"Taylor",True,2,1,1,"forest"),
        ("Casa Sol, a hillside house with a view","Oaxaca, Oaxaca","Mexico","Amazing views",158,4.89,64,"Diego",False,4,2,2,"home"),
        ("Salt House — a coastal hideaway","Margaret River, Australia","Australia","Beachfront",197,4.96,89,"Mia",True,4,2,1,"coast"),
        ("A private pool villa among the palms","Ubud, Bali","Indonesia","Amazing pools",242,4.99,214,"Wayan",True,2,1,1,"tropical"),
    ]
    photo_ids = {
        "coast":["photo-1499793983690-e29da59ef1c2","photo-1518837695005-2083093ee35b"],
        "cabin":["photo-1449158743715-0a90ebb6d2d8","photo-1470770841072-f978cf4d019e"],
        "city":["photo-1600210492486-724fe5c67fb0","photo-1600607687939-ce8a6c25118c"],
        "tropical":["photo-1510414842594-a61c69b5ae57","photo-1519046904884-53103b34b206"],
        "home":["photo-1613490493576-7fde63acd811","photo-1613977257363-707ba9348227"],
        "forest":["photo-1448375240586-882707db888b","photo-1493246507139-91e8fad9978e"],
    }
    with Session() as db:
        if db.scalar(select(Listing.id).limit(1)) is not None: return
        for title, location, country, category, price, rating, reviews, host, superhost, guests, beds, baths, group in samples:
            imgs = [f"https://images.unsplash.com/{p}?auto=format&fit=crop&w=1200&q=85" for p in photo_ids[group]]
            db.add(Listing(title=title,location=location,country=country,category=category,price=price,rating=rating,reviews=reviews,host=host,superhost=superhost,guests=guests,beds=beds,baths=baths,description="A welcoming, thoughtfully designed place to slow down and enjoy the best of the neighborhood.",images="\n".join(imgs),amenities="Wifi,Kitchen,Air conditioning,Free parking"))
        db.commit()
seed_demo_data()
class ListingIn(BaseModel):
    title: str = Field(min_length=3, max_length=180); location: str = Field(min_length=2); country: str = ""; category: str = "All"; price: float = Field(gt=0); guests: int = Field(default=2, ge=1, le=16); beds: int = Field(default=1, ge=1); baths: int = Field(default=1, ge=1); description: str = ""; images: list[str] = []; amenities: list[str] = []
class BookingIn(BaseModel):
    guest_name: str = Field(min_length=2); checkin: date; checkout: date; guests: int = Field(ge=1, le=16)
class BookingOut(BaseModel):
    id: int; listing_id: int; guest_name: str; checkin: date; checkout: date; guests: int; total: float
    class Config: from_attributes = True
def as_listing(x: Listing):
    return {"id":x.id,"title":x.title,"location":x.location,"country":x.country,"category":x.category,"price":x.price,"rating":x.rating,"reviews":x.reviews,"host":x.host,"superhost":x.superhost,"guests":x.guests,"beds":x.beds,"baths":x.baths,"description":x.description,"images":x.images.split("\n") if x.images else [],"amenities":x.amenities.split(",") if x.amenities else []}
app = FastAPI(title="Airbnb Stays API", version="1.0.0", description="Listings, host CRUD, and persistent reservation endpoints")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"], allow_methods=["*"], allow_headers=["*"])
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/listings")
def listings(location: Optional[str] = None, category: Optional[str] = None, min_price: float = 0, max_price: float = 100000, guests: int = 1, limit: int = Query(default=50, le=100), offset: int = 0):
    with Session() as db:
        q = select(Listing).where(Listing.price >= min_price, Listing.price <= max_price, Listing.guests >= guests)
        if location: q = q.where(Listing.location.ilike(f"%{location}%"))
        if category and category != "All": q = q.where(Listing.category == category)
        rows = db.scalars(q.order_by(Listing.id).offset(offset).limit(limit)).all()
        return [as_listing(x) for x in rows]
@app.get("/listings/{listing_id}")
def get_listing(listing_id: int):
    with Session() as db:
        x = db.get(Listing, listing_id)
        if not x: raise HTTPException(404, "Listing not found")
        result = as_listing(x); result["unavailable"] = [{"checkin":b.checkin,"checkout":b.checkout} for b in x.bookings]; return result
@app.post("/listings", status_code=201)
def create_listing(data: ListingIn):
    with Session() as db:
        x = Listing(**data.model_dump(exclude={"images","amenities"}), images="\n".join(data.images), amenities=",".join(data.amenities)); db.add(x); db.commit(); db.refresh(x); return as_listing(x)
@app.put("/listings/{listing_id}")
def update_listing(listing_id: int, data: ListingIn):
    with Session() as db:
        x = db.get(Listing, listing_id)
        if not x: raise HTTPException(404, "Listing not found")
        for k,v in data.model_dump(exclude={"images","amenities"}).items(): setattr(x,k,v)
        x.images="\n".join(data.images); x.amenities=",".join(data.amenities); db.commit(); db.refresh(x); return as_listing(x)
@app.delete("/listings/{listing_id}", status_code=204)
def delete_listing(listing_id: int):
    with Session() as db:
        x=db.get(Listing,listing_id)
        if not x: raise HTTPException(404,"Listing not found")
        db.delete(x); db.commit()
@app.post("/listings/{listing_id}/bookings", status_code=201, response_model=BookingOut)
def create_booking(listing_id: int, data: BookingIn):
    with Session() as db:
        listing=db.get(Listing,listing_id)
        if not listing: raise HTTPException(404,"Listing not found")
        if data.checkout <= data.checkin: raise HTTPException(422,"Checkout must be after check-in")
        if data.guests > listing.guests: raise HTTPException(422,"Guest count exceeds listing capacity")
        conflict=db.scalar(select(Booking).where(Booking.listing_id==listing_id, Booking.checkin < data.checkout, Booking.checkout > data.checkin))
        if conflict: raise HTTPException(409,"Those dates are unavailable")
        nights=(data.checkout-data.checkin).days; total=round(nights*listing.price+95+nights*listing.price*.12,2)
        booking=Booking(listing_id=listing_id,guest_name=data.guest_name,checkin=data.checkin,checkout=data.checkout,guests=data.guests,total=total); db.add(booking); db.commit(); db.refresh(booking); return booking
@app.get("/bookings", response_model=list[BookingOut])
def bookings():
    with Session() as db: return db.scalars(select(Booking).order_by(Booking.checkin)).all()
@app.delete("/bookings/{booking_id}", status_code=204)
def cancel_booking(booking_id: int):
    with Session() as db:
        b=db.get(Booking,booking_id)
        if not b: raise HTTPException(404,"Booking not found")
        db.delete(b); db.commit()

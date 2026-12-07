# Import IGS Data into SQLite

from sqlalchemy import create_engine, Column, Integer, Float, String
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
import pandas as pd
import nh3

# Tracks all defined tables and maps Python classes to DB tables (ORM)
Base = declarative_base ()
# Configures the connection to a local DB file 
engine = create_engine ('sqlite:///igs_data.db')

class CensusTract (Base):
    __tablename__ = 'census_tracts'
    id = Column (Integer, primary_key = True)
    census_tract = Column (String, unique = True)
    inclusion_score = Column (Float)
    growth_score = Column (Float)
    economy_score = Column (Float)
    community_score = Column (Float)

Base.metadata.create_all (engine)

def init_db ():
    df = pd.read_excel ("data/Inclusive_Growth_Score_Data_Export_06-12-2026_210150.xlsx",
                        sheet_name = "Compared to USA", # Selects the intended worksheet
                        header = 1, # Uses the second row as column headers
                        # Preserves the leading zeros in Census Tract codes
                        dtype = {"Census Tract FIPS code": str})
    # Removes missing values from the Census Tract FIPS code Column
    df = df.dropna (subset = ["Census Tract FIPS code"])

    with sessionmaker (bind=engine) () as session:
        ## Removes any existing 'nan' values within the Excel file
        # session.query (CensusTract).filter (CensusTract.census_tract == "nan").delete ()
        # session.commit ()

        # Uses a set to check for duplicates efficiently
        existing_tracts = {row.census_tract for row in session.query (CensusTract.census_tract).all ()}
        for _, row in df.iterrows ():
            if row ["Census Tract FIPS code"] not in existing_tracts:
                tract = CensusTract (
                    # HTML Sanitization prevents XSS
                    census_tract = nh3.clean (str (row ["Census Tract FIPS code"])),
                    inclusion_score = row ["Inclusive Growth Score"],
                    growth_score = row ["Growth"],
                    economy_score = row ["Economy"],
                    community_score = row ["Community"]
                )
                session.add (tract)
        session.commit ()

def get_db ():
    db = sessionmaker (bind=engine) ()
    try:
        yield db
    finally:
        db.close ()

if __name__ == '__main__':
    init_db ()
    with sessionmaker (bind=engine) () as session:
        print ([r.census_tract for r in session.query (CensusTract).all ()])
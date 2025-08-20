from db import Base, engine
from entities.food_analysis import FoodAnalysis

if __name__ == "__main__":
    # Drop and recreate the food_analyses table
    print("Dropping and recreating food_analyses table...")
    Base.metadata.drop_all(bind=engine, tables=[FoodAnalysis.__table__])
    Base.metadata.create_all(bind=engine, tables=[FoodAnalysis.__table__])
    print("Done.")


from sqlalchemy import inspect, text

from app import app
from extensions import db
import models


def migrate():
    with app.app_context():

        print("Checking database...")

        db.create_all()

        inspector = inspect(db.engine)

        migrations = {
            "users": {
                "face_template": "TEXT"
            },
            "attendance": {
                "start_verified_at": "DATETIME",
                "end_verified_at": "DATETIME",
                "latitude": "FLOAT",
                "longitude": "FLOAT",
                "location_accuracy": "FLOAT",
                "location_verified": "BOOLEAN DEFAULT 0",
                "review_status": "VARCHAR(20) DEFAULT 'NOT_REQUIRED'",
                "review_note": "VARCHAR(500)"
            }
        }

        with db.engine.begin() as connection:

            for table_name, columns in migrations.items():

                inspector = inspect(db.engine)
                tables = inspector.get_table_names()

                if table_name not in tables:
                    print("ERROR: Table not found:", table_name)
                    return

                existing_columns = {
                    column["name"]
                    for column in inspector.get_columns(table_name)
                }

                for column_name, column_type in columns.items():

                    if column_name not in existing_columns:
                        connection.execute(
                            text(
                                f"ALTER TABLE {table_name} "
                                f"ADD COLUMN {column_name} {column_type}"
                            )
                        )

                        print("Added:", table_name, column_name)

                    else:
                        print("Already exists:", table_name, column_name)

        print("DATABASE MIGRATION SUCCESS")


if __name__ == "__main__":
    migrate()

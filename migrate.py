
from sqlalchemy import inspect, text
from app import app
from extensions import db
import models


def migrate():

    with app.app_context():

        print("Checking database...")

        db.create_all()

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
            },

            "timetable": {
                "classroom_latitude": "FLOAT",
                "classroom_longitude": "FLOAT",
                "allowed_radius": "FLOAT DEFAULT 100"
            }
        }

        try:

            with db.engine.begin() as connection:

                inspector = inspect(db.engine)
                existing_tables = inspector.get_table_names()

                for table_name, columns in migrations.items():

                    if table_name not in existing_tables:
                        print("ERROR: Table not found:", table_name)
                        continue

                    inspector = inspect(db.engine)

                    existing_columns = {
                        column["name"]
                        for column in inspector.get_columns(table_name)
                    }

                    for column_name, column_type in columns.items():

                        if column_name not in existing_columns:

                            sql = (
                                f"ALTER TABLE {table_name} "
                                f"ADD COLUMN {column_name} {column_type}"
                            )

                            connection.execute(text(sql))

                            print(
                                "Added:",
                                table_name,
                                column_name
                            )

                        else:

                            print(
                                "Already exists:",
                                table_name,
                                column_name
                            )

            print("\nDATABASE MIGRATION SUCCESS")

        except Exception as error:

            print("\nDATABASE MIGRATION FAILED")
            print("Error:", error)


if __name__ == "__main__":
    migrate()

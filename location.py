
import math


def calculate_distance(lat1, lon1, lat2, lon2):
    earth_radius = 6371000

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)

    dlat = lat2 - lat1
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return earth_radius * 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )


def verify_location(
    student_lat,
    student_lon,
    classroom_lat,
    classroom_lon,
    allowed_radius=100
):
    try:
        values = [
            student_lat,
            student_lon,
            classroom_lat,
            classroom_lon
        ]

        if any(v is None for v in values):
            return {
                "verified": False,
                "message": "Location unavailable"
            }

        distance = calculate_distance(
            float(student_lat),
            float(student_lon),
            float(classroom_lat),
            float(classroom_lon)
        )

        return {
            "verified": distance <= allowed_radius,
            "distance_meters": round(distance, 2),
            "message": (
                "Within campus radius"
                if distance <= allowed_radius
                else "Outside allowed radius"
            )
        }

    except (ValueError, TypeError):
        return {
            "verified": False,
            "message": "Invalid location coordinates"
        }

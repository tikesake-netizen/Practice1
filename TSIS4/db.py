
import psycopg2

from config import (
    DB_NAME,
    DB_USER,
    DB_PASSWORD,
    DB_HOST,
    DB_PORT
)


# Connect to PostgreSQL
def get_connection():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )


# Register player or find existing player
def get_or_create_player(username):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO players (username)
            VALUES (%s)
            ON CONFLICT (username) DO NOTHING
            """,
            (username,)
        )

        cursor.execute(
            "SELECT id FROM players WHERE username = %s",
            (username,)
        )

        player_id = cursor.fetchone()[0]

        connection.commit()

        return player_id

    finally:
        cursor.close()
        connection.close()


# Save game result
def save_score(player_id, score, level):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO game_sessions
            (player_id, score, level_reached)
            VALUES (%s, %s, %s)
            """,
            (player_id, score, level)
        )

        connection.commit()

    finally:
        cursor.close()
        connection.close()


# Get top 10 results
def get_top_players():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT players.username,
                   MAX(game_sessions.score) AS best_score
            FROM players
            JOIN game_sessions
                ON players.id = game_sessions.player_id
            GROUP BY players.id, players.username
            ORDER BY best_score DESC
            LIMIT 10
            """
        )

        results = cursor.fetchall()

        return results

    finally:
        cursor.close()
        connection.close()


# Get personal best score
def get_personal_best(player_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT COALESCE(MAX(score), 0)
            FROM game_sessions
            WHERE player_id = %s
            """,
            (player_id,)
        )

        result = cursor.fetchone()[0]

        return result

    finally:
        cursor.close()
        connection.close()

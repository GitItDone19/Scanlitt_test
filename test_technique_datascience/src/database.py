import sqlite3

import pandas as pd

QUERIES = {
    "Teams with the most wins": """
        SELECT team, COUNT(*) AS wins
        FROM (
            SELECT home_team AS team FROM matches WHERE result = 'H'
            UNION ALL
            SELECT away_team AS team FROM matches WHERE result = 'A'
        )
        GROUP BY team
        ORDER BY wins DESC
        LIMIT 10
    """,
    "Average goals per match by decade": """
        SELECT (CAST(strftime('%Y', date) AS INTEGER) / 10) * 10 AS decade,
               COUNT(*) AS matches,
               ROUND(AVG(total_goals), 2) AS average_goals
        FROM matches
        GROUP BY decade
        ORDER BY decade
    """,
    "Results on home ground and neutral ground": """
        SELECT CASE WHEN neutral = 1 THEN 'Neutral ground' ELSE 'Home ground' END AS ground,
               COUNT(*) AS matches,
               ROUND(100.0 * SUM(result = 'H') / COUNT(*), 1) AS home_win_percent,
               ROUND(100.0 * SUM(result = 'D') / COUNT(*), 1) AS draw_percent,
               ROUND(100.0 * SUM(result = 'A') / COUNT(*), 1) AS away_win_percent
        FROM matches
        GROUP BY ground
    """,
    "Tournaments with the most goals per match (100 matches or more)": """
        SELECT tournament, COUNT(*) AS matches, ROUND(AVG(total_goals), 2) AS average_goals
        FROM matches
        GROUP BY tournament
        HAVING COUNT(*) >= 100
        ORDER BY average_goals DESC
        LIMIT 10
    """,
}


def save_matches(df, path):
    connection = sqlite3.connect(path)
    df.to_sql("matches", connection, if_exists="replace", index=False)
    connection.close()


def run_query(sql, path):
    connection = sqlite3.connect(path)
    result = pd.read_sql_query(sql, connection)
    connection.close()
    return result

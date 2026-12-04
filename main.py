# How to create local MCP server
from fastmcp import FastMCP
import os
import sqlite3

# creating database file named as "expenses_db" where all transactions will be stored
DB_PATH = os.path.join(os.path.dirname(__file__), "expenses_db")

# path of categories.json file
CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

# creating mcp server instance
mcp = FastMCP("ExpenseTracker")

# creating table named as "expenses" with columns
def init_db():
    # connecting our database using sqlite library and getting cursor object
    with sqlite3.connect(DB_PATH) as c:
        # executing sql query
        c.execute("""
        CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        subcategory TEXT DEFAULT '',
        note TEXT DEFAULT ''
        )
        """)

# executing above function to create table in database
init_db()

# creating a tool to add expense in database
@mcp.tool()
def add_expense(date, amount, category, subcategory="", note=""):
    '''Add a new expense entry to the database'''
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            "Insert into expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (date, amount, category, subcategory, note)
        )
        return {"status" : "ok", "id" : cur.lastrowid}

# creating a tool to show transactions from database within given date range 
@mcp.tool()
def list_expenses(start_date, end_date):
    '''list expense entries within an inclusive date range.'''
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            """
            SELECT id, date, amount, category, subcategory, note
            from expenses 
            WHERE date BETWEEN ? AND ?
            ORDER BY ASC
            """,
            (start_date, end_date)
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

# create a tool to summarize expenses by category within given date range
@mcp.tool()
def summarize(start_date, end_date, category=None):
    '''summarize expenses by category within an inclusive date range.'''
    with sqlite3.connect(DB_PATH) as c:
        # fetching category and sum(amount) (but category is optional)
        query = (
            """
            SELECT category, SUM(amount) AS total_amount
            from expenses
            WHERE date BETWEEN ? AND ?"""
        )
        params = [start_date, end_date]

        # if category mentioned adding "AND category to the above query"
        if category:
            query += " AND category =?"
            params.append(category)
        # after that also adding below additional query to it
        query += " GROUP BY category ORDER BY category ASC"

        cur = c.execute(query, params)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

# reading json file and returning the data 
@mcp.resource("expense://categories", mime_type="application/json")
def categories():
    # read fresh each time so you can edit the file without restarting
    with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
        return f.read()

# start the server
# host = 0.0.0.0. - ready to take an IP address requests
# transport is streamable HTTP
if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)


"""
Project Database Manager
Creates and manages SQLite database per ETL project
"""

import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import json


class ProjectDatabase:
    """Manage SQLite database for an ETL project"""
    
    def __init__(self, project_dir: Path):
        self.project_dir = Path(project_dir)
        self.db_path = self.project_dir / "project.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = None
        self.connect()
    
    def connect(self):
        """Connect to SQLite database"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Dict-like access
        print(f"✅ Connected to: {self.db_path}")
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def create_table_from_schema(self, schema: Dict[str, Any]):
        """
        Create table based on detected schema
        
        Args:
            schema: {
                "table_name": "raw_gebruikers_20251123",
                "columns": [
                    {"name": "voornaam", "type": "TEXT", "nullable": True},
                    ...
                ]
            }
        """
        table_name = schema["table_name"]
        columns = schema["columns"]
        
        # Build CREATE TABLE SQL
        col_definitions = []
        for col in columns:
            nullable = "NULL" if col["nullable"] else "NOT NULL"
            col_def = f'"{col["name"]}" {col["type"]} {nullable}'
            col_definitions.append(col_def)
        
        # Add metadata columns
        col_definitions.extend([
            "_imported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
            "_row_id INTEGER PRIMARY KEY AUTOINCREMENT"
        ])
        
        sql = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            {', '.join(col_definitions)}
        )
        """
        
        self.conn.execute(sql)
        self.conn.commit()
        print(f"✅ Created table: {table_name}")
    
    def insert_dataframe(self, df: pd.DataFrame, table_name: str):
        """
        Insert pandas DataFrame into table
        
        Args:
            df: Source data
            table_name: Target table
        """
        # Sanitize column names
        df = df.copy()
        df.columns = [self._sanitize_name(col) for col in df.columns]
        
        # Insert data
        df.to_sql(table_name, self.conn, if_exists='append', index=False)
        print(f"✅ Inserted {len(df)} rows into {table_name}")
    
    def query(self, sql: str, params: tuple = ()) -> List[Dict]:
        """
        Execute SELECT query and return results as list of dicts
        """
        cursor = self.conn.execute(sql, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def get_table_info(self, table_name: str) -> Dict:
        """
        Get metadata about a table
        """
        # Column info
        cursor = self.conn.execute(f"PRAGMA table_info({table_name})")
        columns = [dict(row) for row in cursor.fetchall()]
        
        # Row count
        cursor = self.conn.execute(f"SELECT COUNT(*) as count FROM {table_name}")
        row_count = cursor.fetchone()['count']
        
        return {
            "table_name": table_name,
            "columns": columns,
            "row_count": row_count
        }
    
    def list_tables(self) -> List[str]:
        """List all tables in database"""
        cursor = self.conn.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        return [row['name'] for row in cursor.fetchall()]
    
    def get_sample_data(self, table_name: str, limit: int = 10) -> List[Dict]:
        """Get sample rows from table"""
        return self.query(f"SELECT * FROM {table_name} LIMIT ?", (limit,))
    
    def _sanitize_name(self, name: str) -> str:
        """Convert column name to SQL-safe format"""
        # Remove special chars, replace spaces with underscore
        import re
        name = re.sub(r'[^\w\s-]', '', str(name))
        name = re.sub(r'[-\s]+', '_', name)
        return name.lower()

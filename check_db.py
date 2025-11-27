import sqlite3
import json

def check_db():
    try:
        conn = sqlite3.connect('test.db')
        cursor = conn.cursor()
        
        print("Projects:")
        cursor.execute("SELECT id, project_name, status FROM projects")
        projects = cursor.fetchall()
        for p in projects:
            print(p)
            
        if projects:
            project_id = projects[0][0]
            print(f"\nChecking metadata for project {project_id}:")
            cursor.execute("SELECT id FROM design_metadata WHERE project_id=?", (project_id,))
            meta = cursor.fetchone()
            print(f"Metadata exists: {meta is not None}")
            
            print(f"\nChecking generated documents for project {project_id}:")
            cursor.execute("SELECT id, pdf_path FROM generated_documents WHERE project_id=?", (project_id,))
            doc = cursor.fetchone()
            print(f"Document: {doc}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    check_db()

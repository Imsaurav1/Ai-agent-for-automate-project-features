from pathlib import Path

LOCAL_PATH = "./website"

def write_file(filename: str, content: str):
    """Write content to a file in website folder"""
    if ".git" in filename:
        print("🚫 Skipping forbidden path:", filename)
        return
    filepath = Path(LOCAL_PATH) / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"📝 File written: {filename}")
    return str(filepath)

def read_file(filename: str) -> str:
    """Read a file from website folder"""
    filepath = Path(LOCAL_PATH) / filename
    if not filepath.exists():
        return f"File {filename} not found"
    
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def delete_file(filename: str):
    """Delete a file"""
    filepath = Path(LOCAL_PATH) / filename
    if filepath.exists():
        filepath.unlink()
        print(f"🗑️ Deleted: {filename}")
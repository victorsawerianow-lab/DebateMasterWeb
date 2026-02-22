import os

def export_all_code():
    output_file = "all_code_export.txt"
    root_dir = "."
    
    # Extensions to include
    valid_extensions = {".py", ".html", ".css", ".js", ".md"}
    
    # Directories/files to exclude
    exclude_dirs = {".git", "venv", "__pycache__", "instance", ".gemini", "node_modules"}
    exclude_files = {output_file, "export_code.py"}

    with open(output_file, "w", encoding="utf-8") as outfile:
        outfile.write("="*80 + "\n")
        outfile.write("DEBATEMASTER WEB - COMPLETE CODE EXPORT\n")
        outfile.write("="*80 + "\n\n")

        for dirpath, dirnames, filenames in os.walk(root_dir):
            # Modify dirnames in-place to avoid traversing excluded directories
            dirnames[:] = [d for d in dirnames if d not in exclude_dirs]
            
            for filename in filenames:
                if filename in exclude_files:
                    continue
                
                ext = os.path.splitext(filename)[1].lower()
                if ext in valid_extensions:
                    filepath = os.path.join(dirpath, filename)
                    
                    try:
                        with open(filepath, "r", encoding="utf-8") as infile:
                            content = infile.read()
                            
                        outfile.write("="*80 + "\n")
                        outfile.write(f"FILE: {filepath}\n")
                        outfile.write("="*80 + "\n")
                        outfile.write(content)
                        outfile.write("\n\n")
                    except Exception as e:
                        outfile.write("="*80 + "\n")
                        outfile.write(f"ERROR READING FILE: {filepath} - {str(e)}\n")
                        outfile.write("="*80 + "\n\n")

    print(f"Code successfully exported to {output_file}")

if __name__ == "__main__":
    export_all_code()

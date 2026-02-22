import re

def update_file(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()

    # Replacements for tailwind heights in speech.html
    content = re.sub(r'\bh-16\b', 'min-h-[100px] overflow-hidden', content)
    content = re.sub(r'\bh-20\b', 'min-h-[120px] overflow-hidden', content)
    content = re.sub(r'\bh-24\b', 'min-h-[150px] overflow-hidden', content)
    content = re.sub(r'\bh-32\b', 'min-h-[200px] overflow-hidden', content)
    content = re.sub(r'\bh-64\b', 'min-h-[400px] overflow-hidden', content)
    
    # Replacements for prep.html specific rows
    content = re.sub(r'\brows="2"\b', 'min-h-[100px] overflow-hidden', content)
    content = re.sub(r'\brows="3"\b', 'min-h-[150px] overflow-hidden', content)
    
    content = content.replace("resize-y", "resize-none")

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)

update_file(r"c:\Users\victora\Desktop\Projects\DebateMasterWeb\templates\active\speech.html")
update_file(r"c:\Users\victora\Desktop\Projects\DebateMasterWeb\templates\active\prep.html")

# also update base.html to include the auto-resize script
with open(r"c:\Users\victora\Desktop\Projects\DebateMasterWeb\templates\base.html", 'r', encoding='utf-8') as f:
    base_content = f.read()

if "autoResize(textarea)" not in base_content:
    script = """
    <script>
        // Global Auto-resize for all textareas
        function autoResize(textarea) {
            textarea.style.height = 'auto';
            textarea.style.height = (textarea.scrollHeight + 5) + 'px';
        }
        document.addEventListener('input', function (e) {
            if (e.target.tagName.toLowerCase() === 'textarea') {
                autoResize(e.target);
            }
        }, false);
        
        // Initial resize for loaded content
        document.addEventListener('DOMContentLoaded', () => {
            setTimeout(() => {
                document.querySelectorAll('textarea').forEach(autoResize);
            }, 100);
        });
    </script>
</body>
"""
    base_content = base_content.replace("</body>", script)
    with open(r"c:\Users\victora\Desktop\Projects\DebateMasterWeb\templates\base.html", 'w', encoding='utf-8') as f:
        f.write(base_content)

print("Update finished.")

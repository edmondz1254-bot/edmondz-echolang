from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import sys
import re

if len(sys.argv) > 1:
    ECHL_FILE = os.path.abspath(sys.argv[1])
else:
    PROJECT_PATH = "/home/edmondz/Downloads/VS and python/python and EchoLang"
    ECHL_FILE = os.path.join(PROJECT_PATH, "test.echl")

MEMORY = {}

# Master Plain-English Vocabulary Matrix
TAG_VOCABULARY = {
    "paragraph": "p", "bold": "b", "italic": "i", "link": "a", "underline": "u",
    "header1": "h1", "header2": "h2", "header3": "h3", "header4": "h4", "header5": "h5", "header6": "h6",
    "art_canvas": "div class='art-canvas'", "glowing_box": "div class='glowing-box'",
    "neon_text": "span class='neon-text'", "glitch_text": "span class='glitch-text'",
    "float_box": "div class='float-animation'", "pulse_box": "div class='pulse-animation'",
    "layout_grid": "div class='layout-grid'", "grid_card": "div class='grid-card'",
    "center_block": "div class='center-block'"
}

def generate_full_html():
    global MEMORY
    MEMORY.clear()
    
    if not os.path.exists(ECHL_FILE):
        return f"<h1>Runtime Error: File '{ECHL_FILE}' missing!</h1>"

    html_output = """<!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>EchoLang Custom Art Hub</title>
        <style>
            :root {
                --bg-color: #0b0b0e; --text-color: #e1e1e6;
                --anim-speed: 2s; --glow-color: #00ff87;
                --grid-count: 2;
            }
            body { background-color: var(--bg-color); color: var(--text-color); font-family: system-ui, sans-serif; padding: 40px; line-height: 1.7; }
            h1, h2, h3, h4, h5, h6 { color: var(--glow-color); margin-top: 10px; text-transform: uppercase; letter-spacing: 1px; }
            p { font-size: 17px; opacity: 0.9; }
            b { color: #60efff; }
            
            .layout-grid { display: grid; grid-template-columns: repeat(var(--grid-count), 1fr); gap: 20px; margin: 25px 0; }
            .grid-card { background: rgba(30, 30, 38, 0.6); backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; transition: 0.3s; }
            .grid-card:hover { transform: translateY(-5px); border-color: var(--glow-color); }
            .center-block { display: flex; flex-direction: column; align-items: center; text-align: center; justify-content: center; margin: 30px 0; }
            
            .art-canvas { background: #141419; border: 3px dashed #ff4757; padding: 25px; border-radius: 12px; }
            .glowing-box { border: 2px solid var(--glow-color); box-shadow: 0 0 15px var(--glow-color); padding: 25px; border-radius: 8px; background: rgba(0,0,0,0.4); }
            
            .float-animation { animation: float var(--anim-speed) ease-in-out infinite; }
            .pulse-animation { animation: pulse var(--anim-speed) infinite ease-in-out; }
            @keyframes float { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-12px); } }
            @keyframes pulse { 0%, 100% { opacity: 0.8; } 50% { opacity: 1; box-shadow: 0 0 20px var(--glow-color); } }
            .neon-text { color: #fff; text-shadow: 0 0 8px var(--glow-color); }
            .glitch-text { color: #ff4757; animation: shake 0.3s infinite; display: inline-block; }
            @keyframes shake { 0%, 100% { transform: translateX(0); } 50% { transform: translateX(2px); } }
            
            .variable-display { background: #222; border-radius: 4px; padding: 2px 6px; color: #60efff; font-family: monospace; }
        </style>
    </head>
    <body>
    """

    with open(ECHL_FILE, "r") as file:
        for line in file:
            clean = line.strip()
            if not clean or clean.startswith("//"): continue

            if clean.startswith("[grid_columns=") and clean.endswith("]"):
                html_output += f"<style> :root {{ --grid-count: {clean[14:-1].strip()}; }} </style>\n"
                continue
            if clean.startswith("[canvas_color=") and clean.endswith("]"):
                html_output += f"<style> :root {{ --bg-color: {clean[14:-1].strip()}; }} </style>\n"
                continue
            if clean.startswith("[glow_color=") and clean.endswith("]"):
                html_output += f"<style> :root {{ --glow-color: {clean[12:-1].strip()}; }} </style>\n"
                continue
            if clean.startswith("[animate_speed=") and clean.endswith("]"):
                html_output += f"<style> :root {{ --anim-speed: {clean[15:-1].strip()}; }} </style>\n"
                continue

            if clean.startswith("[set_") and "]" in clean:
                closing_idx = clean.find("]")
                tag_content = clean[5:closing_idx]
                if "=" in tag_content:
                    v_name, v_val = tag_content.split("=", 1)
                    MEMORY[v_name.strip()] = v_val.strip()
                continue
            if clean.startswith("[print_") and clean.endswith("]"):
                v_name = clean[7:-1].strip()
                if v_name in MEMORY:
                    html_output += f"<span class='variable-display'>{MEMORY[v_name]}</span>\n"
                continue

            # --- PARSER MATRIX ---
            translated_line = clean
            for word, native_tag in TAG_VOCABULARY.items():
                if "class=" in native_tag:
                    html_element = native_tag.split(" ")[0]
                    translated_line = re.sub(rf"\[{word}\]", f"<{native_tag}>", translated_line)
                    translated_line = re.sub(rf"\[/{word}\]", f"</{html_element}>", translated_line)
                else:
                    translated_line = re.sub(rf"\[{word}\]", f"<{native_tag}>", translated_line)
                    translated_line = re.sub(rf"\[/{word}\]", f"</{native_tag}>", translated_line)

            html_output += f"{translated_line}\n"

    html_output += "</body></html>"
    return html_output

class EchoLangServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(bytes(generate_full_html(), "utf-8"))

if __name__ == "__main__":
    server = HTTPServer(('', 0), EchoLangServer)
    print("🌐 =================================================== 🌐")
    print("🚀 ECHOLANG LOCALHOST SANDBOX ONLINE!")
    print(f"🌍 Live Testing URL: http://localhost:{server.server_address[1]}")
    print("🌐 =================================================== 🌐")
    server.serve_forever()

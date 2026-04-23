import sys
import os
import hashlib
import difflib
import json
from androguard.core.apk import APK
from androguard.core.dex import DEX

# Updated HTML/CSS/JS Template for the MT Manager-style interleaved report
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MT Manager Comparison Report</title>
    <style>
        :root {
            --bg-color: #ffffff;
            --text-color: #333333;
            --sidebar-bg: #f5f5f5;
            --diff-orig-bg: #e6ffed; /* MT Green for original */
            --diff-mod-bg: #f8f9fa;  /* MT Grey for modified */
            --border-color: #e1e4e8;
            --line-num-color: #888888;
        }
        body {
            font-family: monospace;
            margin: 0;
            display: flex;
            height: 100vh;
            color: var(--text-color);
            background-color: var(--bg-color);
        }
        #sidebar {
            width: 300px;
            background-color: var(--sidebar-bg);
            border-right: 1px solid var(--border-color);
            overflow-y: auto;
            padding: 10px;
            font-family: sans-serif;
        }
        #content {
            flex-grow: 1;
            overflow-y: auto;
            padding: 0;
        }
        .tree-node { margin-left: 15px; cursor: pointer; }
        .tree-node-label { padding: 4px; display: block; border-radius: 4px; font-size: 14px; }
        .tree-node-label:hover { background-color: #e1e4e8; }
        .tree-node-label.active { background-color: #007bff; color: white; }
        .tree-children { display: none; }
        .tree-node.expanded > .tree-children { display: block; }
        
        .diff-table { width: 100%; border-collapse: collapse; font-size: 13px; table-layout: fixed; }
        .diff-line { display: table-row; }
        .line-num { 
            width: 40px; 
            text-align: right; 
            padding: 0 5px; 
            color: var(--line-num-color); 
            border-right: 1px solid #eeeeee;
            user-select: none;
            display: table-cell;
        }
        .line-content { 
            padding: 0 10px; 
            white-space: pre-wrap; 
            word-break: break-all;
            display: table-cell;
        }
        
        .orig-line { background-color: var(--diff-orig-bg); }
        .mod-line { background-color: var(--diff-mod-bg); }
        .equal-line { background-color: white; }
        
        .meta-header { 
            background: #444; 
            color: white; 
            padding: 10px; 
            font-family: sans-serif;
            position: sticky;
            top: 0;
            z-index: 100;
        }
        .method-header {
            background: #f1f1f1;
            padding: 10px;
            font-weight: bold;
            border-bottom: 1px solid var(--border-color);
        }
        .toggle-icon::before { content: '▶'; display: inline-block; width: 1em; transform: rotate(0deg); transition: transform 0.2s; }
        .expanded > .tree-node-label > .toggle-icon::before { transform: rotate(90deg); }
    </style>
</head>
<body>
    <div id="sidebar">
        <h3>📂 Modified Packages</h3>
        <hr>
        <div id="file-tree"></div>
    </div>
    <div id="content">
        <div class="meta-header">
            <div id="report-title">APK Comparison Report</div>
            <div style="font-size: 12px; opacity: 0.8;">
                Orig: <span id="orig-name"></span> | Mod: <span id="mod-name"></span>
            </div>
        </div>
        <div id="diff-view">
            <div style="padding: 20px; font-family: sans-serif;">Select a class from the sidebar to view the interleaved comparison.</div>
        </div>
    </div>

    <script>
        const data = {{DATA_JSON}};

        function buildTree(container, node, path = '') {
            Object.keys(node).sort().forEach(key => {
                const nodeDiv = document.createElement('div');
                nodeDiv.className = 'tree-node';
                const label = document.createElement('span');
                label.className = 'tree-node-label';
                
                if (typeof node[key] === 'object' && !node[key].__diff__) {
                    label.innerHTML = `<span class="toggle-icon"></span> ${key}`;
                    nodeDiv.appendChild(label);
                    const children = document.createElement('div');
                    children.className = 'tree-children';
                    buildTree(children, node[key], path ? `${path}.${key}` : key);
                    nodeDiv.appendChild(children);
                    label.onclick = (e) => { e.stopPropagation(); nodeDiv.classList.toggle('expanded'); };
                } else {
                    label.innerHTML = `📄 ${key}`;
                    nodeDiv.appendChild(label);
                    label.onclick = (e) => {
                        e.stopPropagation();
                        document.querySelectorAll('.tree-node-label').forEach(l => l.classList.remove('active'));
                        label.classList.add('active');
                        showDiff(node[key]);
                    };
                }
                container.appendChild(nodeDiv);
            });
        }

        function showDiff(classDiff) {
            const container = document.getElementById('diff-view');
            container.innerHTML = '';
            
            classDiff.methods.forEach(method => {
                const methodDiv = document.createElement('div');
                methodDiv.className = 'method-container';
                methodDiv.innerHTML = `<div class="method-header">${method.name}</div>`;
                
                const table = document.createElement('div');
                table.className = 'diff-table';
                
                method.diff.forEach(line => {
                    const row = document.createElement('div');
                    row.className = 'diff-line';
                    
                    if (line.type === 'orig') row.classList.add('orig-line');
                    else if (line.type === 'mod') row.classList.add('mod-line');
                    else row.classList.add('equal-line');

                    const n1 = document.createElement('div');
                    n1.className = 'line-num';
                    n1.textContent = line.n1 || '';
                    
                    const n2 = document.createElement('div');
                    n2.className = 'line-num';
                    n2.textContent = line.n2 || '';
                    
                    const content = document.createElement('div');
                    content.className = 'line-content';
                    content.textContent = (line.type === 'orig' ? '- ' : (line.type === 'mod' ? '+ ' : '  ')) + line.text;
                    
                    row.appendChild(n1);
                    row.appendChild(n2);
                    row.appendChild(content);
                    table.appendChild(row);
                });
                
                methodDiv.appendChild(table);
                container.appendChild(methodDiv);
            });
        }

        document.getElementById('orig-name').textContent = data.origName;
        document.getElementById('mod-name').textContent = data.modName;
        buildTree(document.getElementById('file-tree'), data.tree);
    </script>
</body>
</html>
"""

def get_method_hash(method):
    instructions = ""
    try:
        for ins in method.get_instructions():
            instructions += ins.get_name() + ins.get_output() + "\n"
    except Exception:
        return "error"
    return hashlib.sha256(instructions.encode('utf-8')).hexdigest()

def get_method_smali(method):
    output = []
    output.append(f".method {method.get_access_flags_string()} {method.get_name()}{method.get_descriptor()}")
    try:
        for ins in method.get_instructions():
            output.append(f"    {ins.get_name()} {ins.get_output()}")
    except Exception as e:
        output.append(f"    # Error decompiling: {str(e)}")
    output.append(".end method")
    return output

def add_to_tree(tree, class_name, diff_data):
    parts = class_name.strip('L;').split('/')
    current = tree
    for part in parts[:-1]:
        if part not in current:
            current[part] = {}
        current = current[part]
    current[parts[-1]] = diff_data

def compare_apks(orig_path, mod_path, output_path):
    print(f"Analyzing Original: {orig_path}")
    orig_apk = APK(orig_path)
    orig_dex_list = [DEX(d) for d in orig_apk.get_all_dex()]
    
    print(f"Analyzing Modified: {mod_path}")
    mod_apk = APK(mod_path)
    mod_dex_list = [DEX(d) for d in mod_apk.get_all_dex()]

    results_tree = {}
    class_diffs_count = 0

    def build_map(dex_list):
        class_map = {}
        for dex in dex_list:
            for cls in dex.get_classes():
                class_map[cls.get_name()] = cls
        return class_map

    orig_classes = build_map(orig_dex_list)
    mod_classes = build_map(mod_dex_list)
    all_class_names = sorted(set(orig_classes.keys()) | set(mod_classes.keys()))

    print("Comparing classes...")
    for class_name in all_class_names:
        if class_name not in orig_classes or class_name not in mod_classes:
            continue

        orig_cls = orig_classes[class_name]
        mod_cls = mod_classes[class_name]

        orig_methods = {m.get_name() + m.get_descriptor(): m for m in orig_cls.get_methods()}
        mod_methods = {m.get_name() + m.get_descriptor(): m for m in mod_cls.get_methods()}
        all_method_ids = sorted(set(orig_methods.keys()) | set(mod_methods.keys()))
        
        class_diff = {"className": class_name, "methods": [], "__diff__": True}

        for method_id in all_method_ids:
            if method_id not in orig_methods or method_id not in mod_methods:
                continue

            m_orig = orig_methods[method_id]
            m_mod = mod_methods[method_id]

            if get_method_hash(m_orig) != get_method_hash(m_mod):
                smali_orig = get_method_smali(m_orig)
                smali_mod = get_method_smali(m_mod)
                
                method_diff_data = []
                diff = list(difflib.ndiff(smali_orig, smali_mod))
                
                n1, n2 = 1, 1
                for line in diff:
                    if line.startswith('  '):
                        method_diff_data.append({"type": "equal", "n1": n1, "n2": n2, "text": line[2:]})
                        n1 += 1
                        n2 += 1
                    elif line.startswith('- '):
                        method_diff_data.append({"type": "orig", "n1": n1, "n2": "", "text": line[2:]})
                        n1 += 1
                    elif line.startswith('+ '):
                        method_diff_data.append({"type": "mod", "n1": "", "n2": n2, "text": line[2:]})
                        n2 += 1
                    # ignore '?' lines

                class_diff["methods"].append({
                    "name": method_id,
                    "diff": method_diff_data
                })

        if class_diff["methods"]:
            add_to_tree(results_tree, class_name, class_diff)
            class_diffs_count += 1

    final_data = {
        "origName": os.path.basename(orig_path),
        "modName": os.path.basename(mod_path),
        "tree": results_tree
    }

    html_content = HTML_TEMPLATE.replace("{{DATA_JSON}}", json.dumps(final_data))
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"\nComparison complete! {class_diffs_count} modified classes found.")
    print(f"MT Manager-style report saved to: {output_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "test-apks-results")
    orig = os.path.join(data_dir, "original.apk")
    mod = os.path.join(data_dir, "modified.apk")
    out = os.path.join(data_dir, "comparison_report.html")
    
    if len(sys.argv) >= 3:
        orig = sys.argv[1]
        mod = sys.argv[2]
        out = sys.argv[3] if len(sys.argv) > 3 else "comparison_report.html"

    if os.path.exists(orig) and os.path.exists(mod):
        compare_apks(orig, mod, out)
    else:
        print("Usage: python apk_compare.py <original.apk> <modified.apk> [output.html]")

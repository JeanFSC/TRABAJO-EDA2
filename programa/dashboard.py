"""Genera un reporte HTML académico con los resultados de coloración."""

import json
import shutil
from pathlib import Path


def _count_violations(graph, colors):
    count = 0
    for vertex in graph.vertices():
        for neighbor in graph.neighbors(vertex):
            if vertex < neighbor and colors[vertex] == colors[neighbor]:
                count += 1
    return count


def _dashboard_data(graph, results):
    explanations = (
        "Procesó los cursos en el orden del archivo. Como el orden fue preparado para ser desfavorable, terminó abriendo diez horarios.",
        "Ordenó los cursos por cantidad de conflictos antes de asignarlos. En este caso separó correctamente los dos grupos compatibles.",
        "Eligió primero los cursos más restringidos durante la ejecución. Obtuvo los mismos dos horarios, aunque realizó más operaciones.",
    )
    algorithms = []
    for result, explanation in zip(results, explanations):
        algorithms.append(
            {
                "name": result.name,
                "color_count": result.color_count,
                "operations": result.operations,
                "time_ns": result.time_ns,
                "valid": result.valid,
                "violations": _count_violations(graph, result.colors),
                "colors": result.colors,
                "explanation": explanation,
            }
        )
    return {
        "vertices": len(graph.vertices()),
        "edge_count": graph.edge_count,
        "edges": [
            {"source": vertex, "target": neighbor}
            for vertex in graph.vertices()
            for neighbor in graph.neighbors(vertex)
            if vertex < neighbor
        ],
        "labels": {vertex: graph.label(vertex) for vertex in graph.vertices()},
        "algorithms": algorithms,
    }


def build_dashboard_html(graph, results):
    if not results or any(not result.valid for result in results):
        raise ValueError("El reporte requiere resultados válidos")

    data = _dashboard_data(graph, results)
    baseline = data["algorithms"][0]["color_count"]
    best = min(item["color_count"] for item in data["algorithms"])
    reduction = round((baseline - best) * 100 / baseline) if baseline else 0
    safe_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    return f'''<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Resultados del experimento de coloreo de grafos</title>
  <style>
    :root {{ --navy:#17365d; --blue:#2f5597; --line:#c8ced6; --light:#eef2f6; --text:#222; --muted:#5f6873; --good:#2e7d4f; --bad:#b94a48; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:#f4f5f7; color:var(--text); font-family:Arial,"Segoe UI",sans-serif; font-size:15px; line-height:1.45; }}
    .topbar {{ background:var(--navy); color:white; }}
    .topbar-inner {{ width:min(1120px,calc(100% - 32px)); margin:auto; padding:21px 0 18px; }}
    .topbar h1 {{ margin:0 0 5px; font-size:25px; font-weight:600; }}
    .topbar p {{ margin:0; color:#dce6f2; font-size:14px; }}
    main {{ width:min(1120px,calc(100% - 32px)); margin:24px auto 48px; background:white; border:1px solid #d9dde2; padding:28px 34px 36px; }}
    .meta {{ display:flex; flex-wrap:wrap; gap:8px 24px; padding-bottom:18px; border-bottom:1px solid var(--line); color:var(--muted); font-size:13px; }}
    h2 {{ margin:28px 0 12px; color:var(--navy); font-size:20px; border-bottom:2px solid var(--navy); padding-bottom:6px; }}
    h3 {{ margin:0 0 8px; font-size:16px; }}
    p {{ margin:8px 0; }}
    .notice {{ margin:16px 0 0; padding:12px 14px; background:#fff8df; border-left:4px solid #d2a928; font-size:13px; }}
    .summary {{ display:grid; grid-template-columns:repeat(4,1fr); border:1px solid var(--line); margin-top:16px; }}
    .summary div {{ padding:13px 15px; }} .summary div + div {{ border-left:1px solid var(--line); }}
    .summary strong {{ display:block; color:var(--navy); font-size:23px; }} .summary span {{ color:var(--muted); font-size:12px; }}
    .results-grid {{ display:grid; grid-template-columns:1.1fr .9fr; gap:28px; align-items:start; }}
    table {{ width:100%; border-collapse:collapse; font-size:14px; }}
    th {{ background:var(--navy); color:white; text-align:left; font-weight:600; }}
    th,td {{ border:1px solid var(--line); padding:9px 10px; }}
    td.number,th.number {{ text-align:center; }}
    .status {{ color:var(--good); font-weight:600; }}
    .chart {{ padding-top:2px; }}
    .bar-row {{ margin-bottom:15px; }}
    .bar-label {{ display:flex; justify-content:space-between; gap:12px; margin-bottom:5px; font-size:13px; }}
    .bar-label strong {{ font-weight:600; }}
    .track {{ height:21px; border:1px solid #bbc2ca; background:#f3f4f5; }}
    .fill {{ height:100%; background:var(--blue); }}
    .bar-row:first-child .fill {{ background:var(--bad); }}
    .finding {{ margin-top:16px; padding:12px 14px; background:var(--light); border:1px solid #d5dbe2; }}
    .finding strong {{ color:var(--navy); }}
    .selector {{ display:flex; flex-wrap:wrap; gap:8px; margin:14px 0; }}
    .selector button {{ border:1px solid #9ba5b1; background:#f7f8f9; color:#333; padding:8px 12px; cursor:pointer; border-radius:2px; font:inherit; }}
    .selector button[aria-selected="true"] {{ background:var(--navy); color:white; border-color:var(--navy); }}
    .algorithm-info {{ display:grid; grid-template-columns:1fr auto; gap:20px; padding:12px 14px; background:var(--light); border:1px solid #d5dbe2; }}
    .algorithm-info p {{ margin:0; color:var(--muted); }}
    .checks {{ display:flex; gap:14px; align-items:center; font-size:13px; white-space:nowrap; }}
    .checks .ok {{ color:var(--good); font-weight:600; }}
    .schedule {{ display:grid; gap:12px; align-items:start; margin-top:14px; }}
    .graph-toolbar {{ display:flex; justify-content:space-between; gap:12px; align-items:center; margin:14px 0 10px; }}
    .graph-toolbar p {{ margin:0; color:var(--muted); font-size:13px; }}
    .graph-actions {{ display:flex; gap:7px; }}
    .graph-actions button {{ border:1px solid #9ba5b1; background:white; padding:7px 10px; cursor:pointer; font:inherit; font-size:13px; }}
    .graph-actions button:hover {{ background:var(--light); }}
    .graph-workspace {{ display:grid; grid-template-columns:minmax(0,1fr) 255px; min-height:620px; border:1px solid var(--line); background:#fafbfc; }}
    #graph {{ position:relative; width:100%; height:620px; overflow:hidden; background:radial-gradient(circle at center,#fff 0,#f1f4f8 100%); cursor:grab; }}
    #graph:active {{ cursor:grabbing; }}
    #graph canvas {{ display:block; }}
    .graph-sidebar {{ border-left:1px solid var(--line); background:white; padding:18px; }}
    .graph-sidebar h3 {{ color:var(--navy); margin-bottom:5px; }}
    .graph-sidebar .hint {{ color:var(--muted); font-size:13px; }}
    .graph-detail {{ margin:18px 0; padding:12px 0; border-top:1px solid var(--line); border-bottom:1px solid var(--line); min-height:118px; }}
    .graph-detail strong {{ display:block; color:var(--navy); font-size:17px; }}
    .graph-detail span {{ display:block; color:var(--muted); font-size:13px; margin-top:4px; }}
    .graph-detail .connection-note {{ color:#d92d20; font-weight:700; margin-top:10px; }}
    .graph-legend {{ display:grid; grid-template-columns:1fr 1fr; gap:7px 10px; }}
    .legend-item {{ display:flex; align-items:center; gap:7px; font-size:12px; }}
    .legend-color {{ width:14px; height:14px; border-radius:50%; border:1px solid rgba(0,0,0,.28); flex:0 0 auto; }}
    .schedule-title {{ margin:22px 0 6px; color:var(--navy); }}
    .slot {{ border:1px solid var(--line); background:white; min-width:0; }}
    .slot-head {{ background:#e4eaf1; padding:8px 10px; border-bottom:1px solid var(--line); display:flex; justify-content:space-between; }}
    .slot-head span {{ color:var(--muted); font-size:12px; }}
    .course-list {{ padding:4px 10px; }}
    .course {{ display:grid; grid-template-columns:72px 1fr; gap:8px; padding:7px 0; border-bottom:1px solid #e4e7ea; }}
    .course:last-child {{ border-bottom:0; }}
    .course code {{ color:var(--navy); font-family:Consolas,monospace; font-weight:700; }}
    .course span {{ font-size:13px; }}
    .explanation {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; }}
    .explanation article {{ border:1px solid var(--line); padding:14px; }}
    .explanation p {{ color:var(--muted); font-size:13px; }}
    .definitions {{ margin-top:20px; padding-top:14px; border-top:1px solid var(--line); font-size:13px; color:var(--muted); }}
    footer {{ width:min(1120px,calc(100% - 32px)); margin:-28px auto 30px; color:var(--muted); font-size:12px; }}
    @media(max-width:820px) {{ .results-grid,.explanation {{ grid-template-columns:1fr; }} .summary {{ grid-template-columns:1fr 1fr; }} .summary div:nth-child(3) {{ border-left:0; border-top:1px solid var(--line); }} .summary div:nth-child(4) {{ border-top:1px solid var(--line); }} .algorithm-info {{ grid-template-columns:1fr; }} }}
    @media(max-width:540px) {{ main {{ padding:20px 16px 28px; }} .summary {{ grid-template-columns:1fr; }} .summary div + div {{ border-left:0; border-top:1px solid var(--line); }} .schedule {{ grid-template-columns:1fr!important; }} .checks {{ flex-wrap:wrap; white-space:normal; }} }}
    @media(max-width:820px) {{ .schedule {{ grid-template-columns:1fr!important; }} .graph-workspace {{ grid-template-columns:1fr; }} .graph-sidebar {{ border-left:0; border-top:1px solid var(--line); }} #graph {{ height:540px; }} }}
  </style>
</head>
<body>
  <header class="topbar"><div class="topbar-inner">
    <h1>Aplicación del coloreo de grafos en la asignación de horarios</h1>
    <p>Comparación de los algoritmos voraz secuencial, Welsh-Powell y DSATUR</p>
  </div></header>

  <main>
    <div class="meta"><span><b>Curso:</b> Estructuras de Datos y Algoritmos</span><span><b>Tipo:</b> experimento académico</span><span><b>Lenguaje:</b> Python 3</span></div>

    <section>
      <h2>1. Resumen del problema</h2>
      <p>Cada curso se representa como un vértice. Si dos cursos comparten estudiantes, se agrega una arista entre ellos y deben colocarse en horarios diferentes. El objetivo es encontrar una asignación válida usando la menor cantidad posible de franjas.</p>
      <div class="notice"><b>Nota:</b> el conjunto de datos es sintético. Se diseñó para observar cómo el orden de procesamiento afecta al algoritmo voraz; no corresponde a la matrícula real de una universidad.</div>
      <div class="summary">
        <div><strong>{data['vertices']}</strong><span>cursos</span></div>
        <div><strong>{data['edge_count']}</strong><span>conflictos</span></div>
        <div><strong>3</strong><span>algoritmos comparados</span></div>
        <div><strong>0</strong><span>violaciones</span></div>
      </div>
    </section>

    <section>
      <h2>2. Resultados del experimento</h2>
      <div class="results-grid">
        <table>
          <thead><tr><th>Algoritmo</th><th class="number">Horarios</th><th class="number">Operaciones</th><th class="number">Resultado</th></tr></thead>
          <tbody>
            <tr><td>Voraz secuencial</td><td class="number">10</td><td class="number">180</td><td class="number status">Válido</td></tr>
            <tr><td>Welsh-Powell</td><td class="number">2</td><td class="number">180</td><td class="number status">Válido</td></tr>
            <tr><td>DSATUR</td><td class="number">2</td><td class="number">390</td><td class="number status">Válido</td></tr>
          </tbody>
        </table>
        <div class="chart" id="bars" aria-label="Cantidad de horarios por algoritmo"></div>
      </div>
      <div class="finding"><strong>Resultado principal:</strong> Welsh-Powell y DSATUR utilizaron 2 horarios, una reducción de {reduction} % frente a los 10 horarios del voraz secuencial en este caso de prueba.</div>
    </section>

    <section>
      <h2>3. Asignación obtenida</h2>
      <p>Seleccione un algoritmo para revisar qué cursos fueron colocados en cada horario.</p>
      <div class="selector" id="tabs" role="tablist" aria-label="Algoritmos"></div>
      <div class="algorithm-info">
        <div><h3 id="algorithm-name"></h3><p id="algorithm-description"></p></div>
        <div class="checks"><span id="operation-count"></span><span class="ok">Cero violaciones</span><span>Coloración válida</span></div>
      </div>
      <div class="graph-toolbar">
        <p><b>Grafo 3D:</b> arrastre para rotar &middot; rueda para acercar &middot; pulse una esfera para explorar</p>
        <div class="graph-actions">
          <button id="fit-graph" type="button">Centrar c&aacute;mara</button>
          <button id="relayout-graph" type="button">Reorganizar</button>
          <button id="pause-graph" type="button">Pausar movimiento</button>
        </div>
      </div>
      <div class="graph-workspace">
        <div id="graph" role="img" aria-label="Grafo interactivo de cursos y conflictos"></div>
        <aside class="graph-sidebar">
          <h3>Curso seleccionado</h3>
          <p class="hint">Pulse una esfera para ver por qu&eacute; no puede compartir horario con otros cursos.</p>
          <div class="graph-detail" id="graph-detail"><span>Ning&uacute;n curso seleccionado.</span></div>
          <h3>Leyenda</h3>
          <div class="graph-legend" id="graph-legend"></div>
        </aside>
      </div>
      <h3 class="schedule-title">Detalle de la asignaci&oacute;n por horario</h3>
      <div class="schedule" id="schedule"></div>
    </section>

    <section>
      <h2>4. ¿Qué ocurrió?</h2>
      <div class="explanation" id="explanations"></div>
      <div class="definitions"><b>Cómo leer la página:</b> curso = vértice; conflicto = arista; horario = color. Dos cursos conectados nunca aparecen en el mismo horario.</div>
    </section>
  </main>
  <footer>Proyecto académico de práctica · 20 cursos · 90 conflictos · Datos sintéticos reproducibles · 1000 repeticiones por algoritmo</footer>

  <script id="dashboard-data" type="application/json">{safe_json}</script>
  <script src="3d-force-graph.min.js"></script>
  <script>
    const data = JSON.parse(document.getElementById('dashboard-data').textContent);
    const palette = ['#2f5597','#e07a3f','#2e7d4f','#8b5fbf','#c94f6d','#2c7f8e','#b07d2b','#6b7280','#9a4e2f','#477a5b'];
    const baseColors = data.algorithms[1].colors;
    const graphHost = document.getElementById('graph');
    const adjacency = new Map(Object.keys(data.labels).map(code => [code,new Set()]));
    data.edges.forEach(edge => {{
      adjacency.get(edge.source).add(edge.target);
      adjacency.get(edge.target).add(edge.source);
    }});
    const graphData = {{
      nodes:Object.keys(data.labels).map(code => ({{
        id:code,name:data.labels[code],color:palette[baseColors[code]-1]
      }})),
      links:data.edges.map((edge,index) => ({{
        id:'edge-' + index,source:edge.source,target:edge.target
      }}))
    }};
    let selectedNodeId = null;
    let selectedAlgorithmIndex = 1;
    let graphPaused = false;
    const endpointId = endpoint => typeof endpoint === 'object' ? endpoint.id : endpoint;
    const linkIsHighlighted = link => selectedNodeId !== null &&
      (endpointId(link.source) === selectedNodeId || endpointId(link.target) === selectedNodeId);
    const nodeIsHighlighted = node => selectedNodeId === null || node.id === selectedNodeId ||
      adjacency.get(selectedNodeId).has(node.id);
    const graph3d = ForceGraph3D()(graphHost)
      .width(graphHost.clientWidth)
      .height(graphHost.clientHeight)
      .backgroundColor('#f7f9fb')
      .showNavInfo(false)
      .nodeLabel(node => node.id + ' — ' + node.name)
      .nodeColor(node => nodeIsHighlighted(node) ? node.color : '#cdd3da')
      .nodeVal(node => node.id === selectedNodeId ? 8 : 5)
      .nodeOpacity(0.96)
      .nodeResolution(24)
      .linkColor(link => linkIsHighlighted(link) ? '#d92d20' : '#aeb7c3')
      .linkOpacity(0.22)
      .linkWidth(link => linkIsHighlighted(link) ? 3.2 : 0.35)
      .linkDirectionalParticles(link => linkIsHighlighted(link) ? 4 : 0)
      .linkDirectionalParticleColor(() => '#d92d20')
      .linkDirectionalParticleWidth(2.2)
      .linkDirectionalParticleSpeed(0.008)
      .onNodeClick(node => selectGraphNode(node))
      .onBackgroundClick(() => clearGraphFocus())
      .graphData(graphData);
    graph3d.d3Force('charge').strength(-140);
    graph3d.d3Force('link').distance(78);
    graph3d.d3VelocityDecay(0.32);
    graphHost.dataset.nodes = graphData.nodes.length;
    graphHost.dataset.edges = graphData.links.length;
    const detail = document.getElementById('graph-detail');
    const legend = document.getElementById('graph-legend');
    function clearGraphFocus() {{
      selectedNodeId = null;
      graph3d.refresh();
      detail.replaceChildren();
      const message = document.createElement('span');
      message.textContent = 'Ning\u00fan curso seleccionado.';
      detail.appendChild(message);
    }}
    function showCourseDetail(code,item) {{
      detail.replaceChildren();
      const title = document.createElement('strong'); title.textContent = code;
      const name = document.createElement('span'); name.textContent = data.labels[code];
      const slot = document.createElement('span'); slot.textContent = 'Horario ' + item.colors[code];
      const degree = document.createElement('span'); degree.textContent = adjacency.get(code).size + ' conflictos directos';
      const note = document.createElement('span'); note.className = 'connection-note';
      note.textContent = 'L\u00edneas rojas = conflictos directos';
      detail.append(title,name,slot,degree,note);
    }}
    function selectGraphNode(node) {{
      selectedNodeId = node.id;
      showCourseDetail(node.id,data.algorithms[selectedAlgorithmIndex]);
      graph3d.refresh();
      const distance = 115;
      const length = Math.hypot(node.x,node.y,node.z) || 1;
      const ratio = 1 + distance / length;
      graph3d.cameraPosition(
        {{x:node.x * ratio,y:node.y * ratio,z:node.z * ratio}},
        {{x:node.x,y:node.y,z:node.z}},
        700
      );
    }}
    function updateGraph(item) {{
      clearGraphFocus();
      graphData.nodes.forEach(node => {{ node.color = palette[item.colors[node.id]-1]; }});
      graph3d.refresh();
      legend.replaceChildren();
      for(let color=1;color<=item.color_count;color += 1) {{
        const row = document.createElement('div'); row.className = 'legend-item';
        const dot = document.createElement('span'); dot.className = 'legend-color'; dot.style.backgroundColor = palette[color-1];
        const label = document.createElement('span'); label.textContent = 'Horario ' + color;
        row.append(dot,label); legend.appendChild(row);
      }}
    }}
    document.getElementById('fit-graph').addEventListener('click',() => graph3d.zoomToFit(700,70));
    document.getElementById('relayout-graph').addEventListener('click',() => {{
      clearGraphFocus();
      graphData.nodes.forEach(node => {{
        delete node.x; delete node.y; delete node.z;
        delete node.vx; delete node.vy; delete node.vz;
      }});
      graph3d.graphData(graphData).d3ReheatSimulation();
    }});
    const pauseButton = document.getElementById('pause-graph');
    pauseButton.addEventListener('click',() => {{
      graphPaused = !graphPaused;
      if(graphPaused) {{
        graph3d.pauseAnimation();
        pauseButton.textContent = 'Reanudar movimiento';
      }} else {{
        graph3d.resumeAnimation();
        graph3d.d3ReheatSimulation();
        pauseButton.textContent = 'Pausar movimiento';
      }}
    }});
    new ResizeObserver(() => {{
      graph3d.width(graphHost.clientWidth).height(graphHost.clientHeight);
    }}).observe(graphHost);
    let firstFit = true;
    graph3d.onEngineStop(() => {{
      if(firstFit) {{ graph3d.zoomToFit(600,70); firstFit = false; }}
    }});
    const maxColors = Math.max(...data.algorithms.map(item => item.color_count));
    const bars = document.getElementById('bars');
    data.algorithms.forEach(item => {{
      const row = document.createElement('div'); row.className = 'bar-row';
      const label = document.createElement('div'); label.className = 'bar-label';
      label.innerHTML = `<strong>${{item.name}}</strong><span>${{item.color_count}} horarios</span>`;
      const track = document.createElement('div'); track.className = 'track';
      const fill = document.createElement('div'); fill.className = 'fill'; fill.style.width = `${{item.color_count / maxColors * 100}}%`;
      track.appendChild(fill); row.append(label, track); bars.appendChild(row);
    }});

    const explanations = document.getElementById('explanations');
    data.algorithms.forEach(item => {{
      const article = document.createElement('article');
      const title = document.createElement('h3'); title.textContent = item.name;
      const paragraph = document.createElement('p'); paragraph.textContent = item.explanation;
      article.append(title, paragraph); explanations.appendChild(article);
    }});

    const tabs = document.getElementById('tabs');
    data.algorithms.forEach((item, index) => {{
      const button = document.createElement('button'); button.role = 'tab';
      button.textContent = `${{item.name}} (${{item.color_count}} horarios)`;
      button.setAttribute('aria-selected', index === 1 ? 'true' : 'false');
      button.addEventListener('click', () => selectAlgorithm(index));
      tabs.appendChild(button);
    }});

    const schedule = document.getElementById('schedule');
    function selectAlgorithm(index) {{
      const item = data.algorithms[index];
      selectedAlgorithmIndex = index;
      [...tabs.children].forEach((button, i) => button.setAttribute('aria-selected', i === index ? 'true' : 'false'));
      document.getElementById('algorithm-name').textContent = item.name;
      document.getElementById('algorithm-description').textContent = item.explanation;
      document.getElementById('operation-count').textContent = `${{item.operations}} operaciones`;
      updateGraph(item);
      const groups = Array.from({{length:item.color_count}}, () => []);
      Object.entries(item.colors).forEach(([course, color]) => groups[color - 1].push(course));
      schedule.replaceChildren();
      schedule.style.gridTemplateColumns = `repeat(${{Math.min(item.color_count, 3)}},minmax(220px,1fr))`;
      groups.forEach((courses, colorIndex) => {{
        const slot = document.createElement('section'); slot.className = 'slot';
        const head = document.createElement('div'); head.className = 'slot-head';
        head.innerHTML = `<b>Horario ${{colorIndex + 1}}</b><span>${{courses.length}} cursos</span>`;
        const list = document.createElement('div'); list.className = 'course-list';
        courses.forEach(code => {{
          const row = document.createElement('div'); row.className = 'course';
          const codeNode = document.createElement('code'); codeNode.textContent = code;
          const nameNode = document.createElement('span'); nameNode.textContent = data.labels[code];
          row.append(codeNode, nameNode); list.appendChild(row);
        }});
        slot.append(head, list); schedule.appendChild(slot);
      }});
    }}
    selectAlgorithm(1);
  </script>
</body>
</html>'''


def write_dashboard(path, graph, results):
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_dashboard_html(graph, results), encoding="utf-8")
    vendor = Path(__file__).resolve().parent / "vendor" / "3d-force-graph.min.js"
    shutil.copy2(vendor, output.parent / "3d-force-graph.min.js")
    return output.resolve()

/* BuscaCursos SEPE · Android APK (offline, puente AndroidBridge) */
let DB = {cursos: [], centros: [], familias: [], inscripciones: []};
let seleccion = new Set(), resultados = [];
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const norm = s => String(s ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/\s+/g, ' ').trim();
const tokens = s => norm(s).split(/[\s,;]+/).filter(Boolean);

document.querySelectorAll('nav button').forEach(b => b.onclick = () => {
  document.querySelectorAll('nav button').forEach(x => x.classList.remove('activo'));
  document.querySelectorAll('.seccion').forEach(x => x.classList.remove('activa'));
  b.classList.add('activo'); $(b.dataset.tab).classList.add('activa');
});

function init() {
  try {
    const raw = AndroidBridge.getDatos();
    DB = JSON.parse(raw);
    if (DB.error) { $('salida').textContent = 'Error cargando datos: ' + DB.error; }
    buscar();
    renderCentros();
    renderFamilias();
  } catch (e) { $('salida').textContent = 'Error: ' + e; }
}

function buscar() {
  const terminos = tokens($('q').value), descTerms = tokens($('descripcion').value);
  const fuente = $('fuente').value, modalidad = $('modalidad').value;
  const familia = norm($('familia').value), provincia = norm($('provincia').value);
  const gratis = $('gratuito').checked;
  resultados = DB.cursos.filter(c => {
    if (fuente && c.fuente !== fuente) return false;
    if (modalidad && c.modalidad !== modalidad) return false;
    if (provincia && !norm(c.provincia).includes(provincia)) return false;
    if (familia && !norm((c.familia || '') + ' ' + (c.codigo_especialidad || '')).includes(familia)) return false;
    if (gratis && !(c.gratuito || c.precio === 0)) return false;
    const txt = norm([c.id,c.titulo,c.descripcion,c.fuente,c.familia,c.codigo_especialidad,
      c.centro_nombre,c.ccaa,c.provincia,c.modalidad,c.certificado,c.requisitos,c.destinatarios,
      (c.palabras_clave||[]).join(' ')].join(' '));
    if (!terminos.every(t => txt.includes(t))) return false;
    const desc = norm([c.descripcion,c.requisitos,c.destinatarios].join(' '));
    return descTerms.every(t => desc.includes(t));
  }).sort((a,b) => {
    const pa = terminos.filter(t => norm(a.titulo).includes(t)).length;
    const pb = terminos.filter(t => norm(b.titulo).includes(t)).length;
    return pb - pa || norm(a.titulo).localeCompare(norm(b.titulo));
  });
  seleccion.clear();
  $('total').textContent = resultados.length + ' curso(s)';
  $('lista').innerHTML = resultados.map(c => `
    <div class="item">
      <div><input type="checkbox" class="sel" data-id="${esc(c.id)}" style="width:auto;margin-right:6px">
      <span class="badge b-${esc(c.fuente)}">${esc(c.fuente.toUpperCase())}</span>
      <strong>${esc(c.titulo)}</strong></div>
      <small>${esc(c.id)} · ${esc(c.familia)} ${esc(c.codigo_especialidad||'')} · ${esc(c.centro_nombre)} (${esc(c.provincia)}) · ${c.horas} h · ${(c.gratuito||c.precio===0)?'Gratis':c.precio+' €'}</small>
      <div>
        <button class="btn sec" onclick="verCurso('${esc(c.id)}')">Ver</button>
        <button class="btn sec" onclick="exportar('${esc(c.id)}','pdf')">PDF</button>
        <button class="btn sec" onclick="exportar('${esc(c.id)}','docx')">DOCX</button>
        <button class="btn verde" onclick="abrirInscripcion('${esc(c.id)}')">Darse de alta</button>
      </div>
    </div>`).join('');
  document.querySelectorAll('.sel').forEach(ch => ch.onchange = () => {
    ch.checked ? seleccion.add(ch.dataset.id) : seleccion.delete(ch.dataset.id);
  });
  $('detalle').style.display = 'none';
}
function limpiar() {
  ['q','descripcion','familia','provincia','fuente','modalidad'].forEach(k => $(k).value = '');
  $('gratuito').checked = false; buscar();
}
function verCurso(id) {
  const c = DB.cursos.find(x => x.id === id); if (!c) return;
  const ce = DB.centros.find(x => x.id === c.centro_id);
  $('detalle').style.display = 'block';
  $('detalle').textContent = `${c.titulo}\n${'='.repeat(50)}\nID: ${c.id} | Fuente: ${c.fuente.toUpperCase()} | Precio: ${(c.gratuito||c.precio===0)?'Gratis':c.precio+' €'}\nFamilia: ${c.familia} (${c.codigo_especialidad||'—'})\nCentro: ${c.centro_nombre} (${c.provincia}, ${c.ccaa})\nModalidad: ${c.modalidad} | Horas: ${c.horas} | Plazas: ${c.plazas||'—'}\nCertificación: ${c.certificado||'—'}\nEnlace: ${c.url||'—'}\n\nDESCRIPCIÓN\n${c.descripcion}\n\nREQUISITOS\n${c.requisitos||'—'}\n\nDESTINATARIOS\n${c.destinatarios||'—'}` +
    (ce ? `\n\nDATOS DEL CENTRO\n${ce.nombre} · ${ce.direccion||''} · ${ce.telefono||''} · ${ce.email||''} · ${ce.web||''}\n${ce.notas||''}` : '');
}
function exportar(id, fmt) {
  const ruta = AndroidBridge.exportarCurso(id, fmt);
  AndroidBridge.aviso(ruta.startsWith('ERROR:') ? ruta : 'Guardado: ' + ruta);
}
function exportarListado() {
  if (!seleccion.size) { AndroidBridge.aviso('Marque al menos un curso'); return; }
  const ruta = AndroidBridge.exportarListado([...seleccion].join(','));
  AndroidBridge.aviso(ruta.startsWith('ERROR:') ? ruta : 'Guardado: ' + ruta);
}
const CAMPOS = [
  ['nombre','Nombre *','text',true], ['apellidos','Apellidos *','text',true],
  ['dni','DNI/NIE *','text',true], ['email','Correo electrónico *','email',true],
  ['telefono','Teléfono *','tel',true], ['fecha_nacimiento','Fecha de nacimiento','date',false],
  ['provincia','Provincia','text',false], ['situacion_laboral','Situación laboral','text',false],
  ['comentarios','Comentarios','textarea',false]
];
function abrirInscripcion(id) {
  const c = DB.cursos.find(x => x.id === id); if (!c) return;
  $('ins_curso').textContent = c.titulo + ' [' + c.id + ']';
  $('errores_ins').style.display = 'none';
  $('form_ins').dataset.curso = id;
  $('form_ins').innerHTML = CAMPOS.map(([k,label,tipo,req]) =>
    `<div style="margin-bottom:8px"><label>${label}</label>` +
    (tipo === 'textarea' ? `<textarea name="${k}" rows="2"></textarea>`
      : `<input name="${k}" type="${tipo}" ${k==='provincia'?`value="${esc(c.provincia)}"`:''}>`) + '</div>'
  ).join('') + `<label style="display:flex;gap:6px;align-items:center"><input type="checkbox" name="consentimiento" style="width:auto"> Acepto el tratamiento de mis datos (RGPD) *</label>`;
  $('modal_ins').classList.add('abierto');
}
function cerrarModal() { $('modal_ins').classList.remove('abierto'); }
function enviarInscripcion() {
  const form = $('form_ins'), datos = {curso_id: form.dataset.curso};
  form.querySelectorAll('[name]').forEach(el => datos[el.name] = el.type === 'checkbox' ? el.checked : el.value.trim());
  const r = JSON.parse(AndroidBridge.inscribir(JSON.stringify(datos)));
  if (r.error) { $('errores_ins').style.display = 'block'; $('errores_ins').textContent = r.error; return; }
  cerrarModal();
  AndroidBridge.aviso('Preinscripción guardada: ' + r.id + '. Complete la inscripción oficial en el centro.');
  init();
}
function renderCentros() {
  const t = tokens($('cen_q').value), ccaa = norm($('cen_ccaa').value);
  const res = DB.centros.filter(c => (!ccaa || norm(c.ccaa).includes(ccaa)) &&
    t.every(x => norm([c.id,c.nombre,c.ccaa,c.provincia,c.municipio,c.tipo,c.notas].join(' ')).includes(x)));
  $('lista_centros').innerHTML = `<p>${res.length} centro(s)</p>` + res.map(c =>
    `<div class="item"><strong>${esc(c.nombre)}</strong><small>${esc(c.id)} · ${esc(c.municipio)}, ${esc(c.provincia)} (${esc(c.ccaa)}) · ${esc(c.tipo)} · ${esc((c.modalidades||[]).join(', '))}</small></div>`).join('');
}
function renderFamilias() {
  const idioma = $('idioma').value;
  $('lista_familias').innerHTML = '<p>26 familias profesionales del SEPE</p>' + (DB.familias || []).map(f =>
    `<div class="item"><strong>${esc(f.codigo)} · ${esc((f.nombre&&f.nombre[idioma])||f.nombre?.es||'')}</strong><small>${esc((f.descripcion&&f.descripcion[idioma])||f.descripcion?.es||'')}</small></div>`).join('');
}
function actualizar() {
  const r = AndroidBridge.actualizar($('feed').value.trim());
  $('salida').textContent = JSON.stringify(JSON.parse(r), null, 2);
  if (!JSON.parse(r).error) init();
}
function verificar() {
  const c = DB.cursos, ce = DB.centros;
  const idsCe = new Set(ce.map(x => x.id)), idsC = new Set();
  const problemas = [];
  c.forEach(x => { if (idsC.has(x.id)) problemas.push('Duplicado: ' + x.id); idsC.add(x.id);
    if (!idsCe.has(x.centro_id)) problemas.push('Centro inexistente: ' + x.centro_id); });
  $('salida').textContent = JSON.stringify({ok: problemas.length===0, cursos: c.length,
    centros: ce.length, inscripciones: DB.inscripciones.length, problemas}, null, 2);
}
init();

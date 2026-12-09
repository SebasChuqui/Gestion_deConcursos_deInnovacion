// Cada campo: [nombre, etiqueta, tipo, obligatorio, recurso relacionado]
const RECURSOS = {
  concursos: {
    titulo: "Concursos", pk: "Id_concurso",
    texto: f => `${f.nombre} (edición ${f.edicion})`,
    campos: [["nombre", "Nombre", "text", true], ["edicion", "Edición", "number", true]]
  },
  equipos: {
    titulo: "Equipos y propuestas", pk: "Id_equipo",
    texto: f => `${f.propuesta} - ${f.integrante_1}`,
    campos: [["propuesta", "Propuesta", "text", true], ["integrante_1", "Integrante 1", "text", true],
             ["integrante_2", "Integrante 2", "text"], ["integrante_3", "Integrante 3", "text"],
             ["integrante_4", "Integrante 4", "text"]]
  },
  evaluaciones: {
    titulo: "Evaluaciones", pk: "Id_evaluacion",
    texto: f => `#${f.Id_evaluacion} ${f.evaluador}: ${f.nota}`,
    campos: [["evaluador", "Evaluador", "text", true], ["nota", "Nota (0 a 100)", "number", true]]
  },
  registros: {
    titulo: "Inscripciones", pk: "Id_registro",
    campos: [["Id_concurso", "Concurso", "select", true, "concursos"],
             ["Id_equipo", "Equipo", "select", true, "equipos"],
             ["fecha_inscripcion", "Fecha de inscripción", "date", true],
             ["fecha_presentacion", "Fecha de presentación", "date"],
             ["Id_evaluacion", "Evaluación", "select", false, "evaluaciones"]]
  }
};

const $ = s => document.querySelector(s);
let actual = "concursos";
let editando = null;
let relaciones = {};

function crear(etiqueta, texto = "", clase = "") {
  const el = document.createElement(etiqueta);
  el.textContent = texto;
  el.className = clase;
  return el;
}

function avisar(texto, tipo = "success") {
  const caja = $("#mensaje");
  caja.textContent = texto;
  caja.className = `alert alert-${tipo}`;
  setTimeout(() => caja.classList.add("d-none"), 4000);
}

async function api(ruta, metodo = "GET", datos) {
  const cabeceras = { "Content-Type": "application/json" };
  const token = sessionStorage.getItem("token");
  if (token) cabeceras.Authorization = `Bearer ${token}`;
  const respuesta = await fetch(`/api/${ruta}`, {
    method: metodo, headers: cabeceras, body: datos ? JSON.stringify(datos) : undefined
  });
  const json = await respuesta.json();
  if (!respuesta.ok) {
    if (respuesta.status === 401) cerrarSesion();
    avisar(json.error, "danger");
    throw new Error(json.error);
  }
  return json;
}

function pintarTabla(tabla, columnas, filas, acciones) {
  tabla.replaceChildren();
  const cabecera = tabla.createTHead().insertRow();
  columnas.forEach(c => cabecera.append(crear("th", c[1])));
  if (acciones) cabecera.append(crear("th", "Acciones"));
  const cuerpo = tabla.createTBody();
  filas.forEach(fila => {
    const tr = cuerpo.insertRow();
    columnas.forEach(([campo]) => tr.insertCell().textContent = fila[campo] ?? "-");
    if (acciones) acciones(tr.insertCell(), fila);
  });
  if (!filas.length) cuerpo.insertRow().insertCell().textContent = "Sin datos";
}

async function mostrarRecurso(nombre) {
  actual = nombre;
  editando = null;
  const recurso = RECURSOS[nombre];
  relaciones = {};
  for (const [campo, , , , origen] of recurso.campos) {
    if (!origen) continue;
    const filas = await api(origen);
    relaciones[campo] = new Map(filas.map(f => [f[RECURSOS[origen].pk], RECURSOS[origen].texto(f)]));
  }
  pintarFormulario();
  const filas = await api(nombre);
  const visibles = filas.map(f => {
    const copia = { ...f };
    for (const campo in relaciones) copia[campo] = relaciones[campo].get(f[campo]);
    return copia;
  });
  const columnas = [[recurso.pk, "ID"], ...recurso.campos];
  pintarTabla($("#tabla-crud"), columnas, visibles, (celda, fila) => {
    const original = filas.find(f => f[recurso.pk] === fila[recurso.pk]);
    const editar = crear("button", "Editar", "btn btn-warning btn-sm me-1");
    editar.onclick = () => {
      editando = original[recurso.pk];
      pintarFormulario(original);
      window.scrollTo(0, 0);
    };
    const borrar = crear("button", "Eliminar", "btn btn-danger btn-sm");
    borrar.onclick = async () => {
      if (!confirm("¿Eliminar este registro?")) return;
      await api(`${nombre}/${original[recurso.pk]}`, "DELETE");
      avisar("Registro eliminado");
      mostrarRecurso(nombre);
    };
    celda.className = "text-nowrap";
    celda.append(editar, borrar);
  });
}

function pintarFormulario(valores = {}) {
  const form = $("#form-crud");
  form.replaceChildren();
  $("#titulo-form").textContent = `${editando ? "Editar" : "Registrar"}: ${RECURSOS[actual].titulo}`;
  RECURSOS[actual].campos.forEach(([campo, etiqueta, tipo, obligatorio]) => {
    const columna = crear("div", "", "col-md-6");
    const control = document.createElement(tipo === "select" ? "select" : "input");
    if (tipo === "select") {
      control.className = "form-select";
      control.add(new Option(obligatorio ? "Seleccione..." : "Pendiente", ""));
      relaciones[campo].forEach((texto, id) => control.add(new Option(texto, id)));
    } else {
      control.className = "form-control";
      control.type = tipo;
      if (campo === "nota") { control.min = 0; control.max = 100; }
    }
    control.name = campo;
    control.id = campo;
    control.required = !!obligatorio;
    control.value = valores[campo] ?? "";
    const label = crear("label", etiqueta, "form-label");
    label.htmlFor = campo;
    columna.append(label, control);
    form.append(columna);
  });
  const botones = crear("div", "", "col-12");
  botones.append(crear("button", editando ? "Actualizar" : "Guardar", "btn btn-primary me-2"));
  if (editando) {
    const cancelar = crear("button", "Cancelar", "btn btn-secondary");
    cancelar.type = "button";
    cancelar.onclick = () => { editando = null; pintarFormulario(); };
    botones.append(cancelar);
  }
  form.append(botones);
}

$("#form-crud").onsubmit = async e => {
  e.preventDefault();
  const datos = Object.fromEntries(new FormData(e.target));
  if (editando) await api(`${actual}/${editando}`, "PUT", datos);
  else await api(actual, "POST", datos);
  avisar(editando ? "Registro actualizado" : "Registro creado");
  mostrarRecurso(actual);
};

async function mostrarConsultas() {
  const concursos = await api("concursos");
  const select = $("#filtro-concurso");
  select.replaceChildren(...concursos.map(c => new Option(RECURSOS.concursos.texto(c), c.Id_concurso)));
  select.onchange = cargarReportes;
  await cargarReportes();
  pintarTabla($("#tabla-resumen"),
    [["concurso", "Concurso"], ["edicion", "Edición"], ["inscritos", "Inscritos"], ["evaluados", "Evaluados"],
     ["promedio", "Promedio"], ["maxima", "Máxima"], ["minima", "Mínima"]],
    await api("consultas/resumen"));
}

async function cargarReportes() {
  const id = $("#filtro-concurso").value;
  const clasificacion = await api(`consultas/clasificacion?concurso=${id}`);
  clasificacion.forEach((f, i) => f.puesto = i + 1);
  pintarTabla($("#tabla-clasificacion"),
    [["puesto", "Puesto"], ["propuesta", "Propuesta"], ["evaluador", "Evaluador"], ["nota", "Nota"]],
    clasificacion);
  pintarTabla($("#tabla-participantes"),
    [["propuesta", "Propuesta"], ["integrantes", "Integrantes"], ["fecha_inscripcion", "Inscripción"],
     ["fecha_presentacion", "Presentación"], ["nota", "Nota"]],
    await api(`consultas/participantes?concurso=${id}`));
}

function armarPestanas() {
  const nombres = [...Object.entries(RECURSOS).map(([k, r]) => [k, r.titulo]), ["consultas", "Resultados y reportes"]];
  nombres.forEach(([clave, titulo]) => {
    const item = crear("li", "", "nav-item");
    const boton = crear("button", titulo, "nav-link");
    boton.onclick = () => {
      document.querySelectorAll(".nav-link").forEach(b => b.classList.remove("active"));
      boton.classList.add("active");
      const esConsulta = clave === "consultas";
      $("#panel-crud").classList.toggle("d-none", esConsulta);
      $("#panel-consultas").classList.toggle("d-none", !esConsulta);
      esConsulta ? mostrarConsultas() : mostrarRecurso(clave);
    };
    item.append(boton);
    $("#pestanas").append(item);
  });
  $("#pestanas button").click();
}

function actualizarSesion() {
  const dentro = !!sessionStorage.getItem("token");
  $("#form-login").classList.toggle("d-none", dentro);
  $("#btn-salir").classList.toggle("d-none", !dentro);
}

function cerrarSesion() {
  sessionStorage.removeItem("token");
  actualizarSesion();
}

$("#form-login").onsubmit = async e => {
  e.preventDefault();
  const respuesta = await api("login", "POST", Object.fromEntries(new FormData(e.target)));
  sessionStorage.setItem("token", respuesta.token);
  e.target.reset();
  actualizarSesion();
  avisar("Sesión iniciada");
};

$("#btn-salir").onclick = cerrarSesion;

actualizarSesion();
armarPestanas();

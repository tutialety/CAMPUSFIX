export const roles = ['reportante','mesa','tecnico','supervisor'];
export const categories = ['Red','Electricidad','Equipo','Otro'];
export function validate(location, description, category) {
  if (!location.trim() || !categories.includes(category)) throw Error('Ubicación o categoría inválida');
  if (description.trim().length < 10 || description.trim().length > 200) throw Error('Descripción: 10 a 200 caracteres');
}
export function create(items, role, data) {
  if (role !== 'reportante') throw Error('Acceso denegado');
  validate(data.location,data.description,data.category);
  return [...items,{id:Math.max(0,...items.map(x=>x.id))+1,location:data.location.trim(),description:data.description.trim(),category:data.category,status:'Abierta',technician:'',history:['Creada']}];
}
export function transition(items,id,role,action,technician='') {
  const item=items.find(x=>x.id===id); if(!item) throw Error('Folio inexistente');
  let next;
  if(role==='mesa' && action==='assign' && item.status==='Abierta' && technician.trim()) next='Asignada';
  else if(role==='tecnico' && action==='resolve' && item.status==='Asignada') next='Resuelta';
  else if(role==='supervisor' && action==='close' && item.status==='Resuelta') next='Cerrada';
  else throw Error('Transición no permitida');
  return items.map(x=>x.id===id?{...x,status:next,technician:action==='assign'?technician.trim():x.technician,history:[...x.history,next]}:x);
}
export function save(storage,items){storage.setItem('campusfix',JSON.stringify(items));}
function requireList(data){if(!Array.isArray(data)) throw Error('Almacenamiento inválido'); return data;}
export function load(storage){return requireList(JSON.parse(storage.getItem('campusfix')||'[]'));}

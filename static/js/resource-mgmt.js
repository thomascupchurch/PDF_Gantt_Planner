// Resource management logic for frontend
// Usage: window.resources, window.taskResources
window.resources = [];
window.taskResources = [];

function addResource(name) {
  const id = Date.now().toString() + Math.floor(Math.random()*1000);
  window.resources.push({id, name});
  renderResourceList();
}

function assignResourceToTask(taskId, resourceId, allocation=1.0) {
  window.taskResources.push({id: taskId+"_"+resourceId, task_id: taskId, resource_id: resourceId, allocation});
  renderTaskResourceTable();
}

function getTaskResources(taskId) {
  return window.taskResources.filter(tr => tr.task_id == taskId);
}

function getResourceName(resourceId) {
  const r = window.resources.find(r => r.id == resourceId);
  return r ? r.name : "";
}

function renderResourceList() {
  const el = document.getElementById('resource-list');
  if (!el) return;
  el.innerHTML = window.resources.map(r => `<li>${r.name}</li>`).join('');
}

function renderTaskResourceTable() {
  const el = document.getElementById('task-resource-table');
  if (!el) return;
  let html = '<tr><th>Task</th><th>Resource</th><th>Allocation</th></tr>';
  window.taskResources.forEach(tr => {
    html += `<tr><td>${tr.task_id}</td><td>${getResourceName(tr.resource_id)}</td><td>${tr.allocation}</td></tr>`;
  });
  el.innerHTML = html;
}

function detectOverAllocation() {
  // For each resource, sum allocations per time period (simple: per day)
  // This is a basic check, not a full calendar-based allocation
  const overAllocated = [];
  window.resources.forEach(r => {
    let total = 0;
    window.taskResources.forEach(tr => {
      if (tr.resource_id == r.id) total += parseFloat(tr.allocation || 1.0);
    });
    if (total > 1.0) overAllocated.push(r.name);
  });
  return overAllocated;
}

function showOverAllocationAlert() {
  const over = detectOverAllocation();
  if (over.length > 0) {
    alert('Over-allocated resources: ' + over.join(', '));
  }
}

window.addEventListener('DOMContentLoaded', function() {
  renderResourceList();
  renderTaskResourceTable();
});

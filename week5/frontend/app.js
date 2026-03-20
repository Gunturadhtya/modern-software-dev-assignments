async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error(await res.text());
  // 204 No Content has no body
  if (res.status === 204) return null;
  return res.json();
}

function renderNote(n, list) {
  const li = document.createElement('li');
  li.dataset.id = n.id;

  const text = document.createElement('span');
  text.textContent = `${n.title}: ${n.content}`;
  li.appendChild(text);

  // Edit button — switches to inline edit form
  const editBtn = document.createElement('button');
  editBtn.textContent = 'Edit';
  editBtn.onclick = () => {
    const titleInput = document.createElement('input');
    titleInput.value = n.title;
    const contentInput = document.createElement('input');
    contentInput.value = n.content;

    const saveBtn = document.createElement('button');
    saveBtn.textContent = 'Save';
    saveBtn.onclick = async () => {
      const prevTitle = n.title;
      const prevContent = n.content;
      // Optimistic update
      text.textContent = `${titleInput.value}: ${contentInput.value}`;
      li.replaceChildren(text, editBtn, deleteBtn);
      try {
        const updated = await fetchJSON(`/notes/${n.id}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ title: titleInput.value, content: contentInput.value }),
        });
        n.title = updated.title;
        n.content = updated.content;
        text.textContent = `${n.title}: ${n.content}`;
      } catch {
        // Rollback
        text.textContent = `${prevTitle}: ${prevContent}`;
        alert('Save failed — changes rolled back.');
      }
    };

    const cancelBtn = document.createElement('button');
    cancelBtn.textContent = 'Cancel';
    cancelBtn.onclick = () => li.replaceChildren(text, editBtn, deleteBtn);

    li.replaceChildren(titleInput, contentInput, saveBtn, cancelBtn);
  };

  // Delete button — optimistic removal
  const deleteBtn = document.createElement('button');
  deleteBtn.textContent = 'Delete';
  deleteBtn.onclick = async () => {
    // Optimistic: remove from DOM immediately
    li.remove();
    try {
      await fetchJSON(`/notes/${n.id}`, { method: 'DELETE' });
    } catch {
      // Rollback: re-add to list
      list.appendChild(li);
      alert('Delete failed — note restored.');
    }
  };

  li.appendChild(editBtn);
  li.appendChild(deleteBtn);
  list.appendChild(li);
}

async function loadNotes() {
  const list = document.getElementById('notes');
  list.innerHTML = '';
  const notes = await fetchJSON('/notes/');
  for (const n of notes) {
    renderNote(n, list);
  }
}

async function loadActions() {
  const list = document.getElementById('actions');
  list.innerHTML = '';
  const items = await fetchJSON('/action-items/');
  for (const a of items) {
    const li = document.createElement('li');
    li.textContent = `${a.description} [${a.completed ? 'done' : 'open'}]`;
    if (!a.completed) {
      const btn = document.createElement('button');
      btn.textContent = 'Complete';
      btn.onclick = async () => {
        await fetchJSON(`/action-items/${a.id}/complete`, { method: 'PUT' });
        loadActions();
      };
      li.appendChild(btn);
    }
    list.appendChild(li);
  }
}

window.addEventListener('DOMContentLoaded', () => {
  document.getElementById('note-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const title = document.getElementById('note-title').value;
    const content = document.getElementById('note-content').value;
    const note = await fetchJSON('/notes/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, content }),
    });
    e.target.reset();
    const list = document.getElementById('notes');
    renderNote(note, list);
  });

  document.getElementById('action-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const description = document.getElementById('action-desc').value;
    await fetchJSON('/action-items/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ description }),
    });
    e.target.reset();
    loadActions();
  });

  loadNotes();
  loadActions();
});

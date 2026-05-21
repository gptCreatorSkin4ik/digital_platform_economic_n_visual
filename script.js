const projectList = document.getElementById('projectList');
const categoryFilter = document.getElementById('categoryFilter');
const budgetFilter = document.getElementById('budgetFilter');
const resetBtn = document.getElementById('resetBtn');
const emptyState = document.getElementById('emptyState');

let projects = [];

const rub = new Intl.NumberFormat('ru-RU', {
  style: 'currency',
  currency: 'RUB',
  maximumFractionDigits: 0
});

function renderCards(items) {
  projectList.innerHTML = '';

  if (!items.length) {
    emptyState.classList.remove('hidden');
    return;
  }

  emptyState.classList.add('hidden');

  items.forEach((project) => {
    const card = document.createElement('article');
    card.className = 'project-card';
    card.innerHTML = `
      <h3>${project.name}</h3>
      <p class="meta">${project.category} • ${project.stage}</p>
      <p>${project.description}</p>
      <p><strong>Бюджет:</strong> ${rub.format(project.budget)}</p>
      <p><strong>Стартапер:</strong> ${project.founder}</p>
      <a class="contact" href="mailto:${project.contact}">Связаться с проектом</a>
    `;

    projectList.appendChild(card);
  });
}

function applyFilters() {
  const category = categoryFilter.value;
  const maxBudget = Number(budgetFilter.value) || Infinity;

  const filtered = projects.filter((project) => {
    const categoryMatch = category === 'all' || project.category === category;
    const budgetMatch = project.budget <= maxBudget;
    return categoryMatch && budgetMatch;
  });

  renderCards(filtered);
}

function initCategories(data) {
  const categories = [...new Set(data.map((item) => item.category))].sort();
  categories.forEach((category) => {
    const option = document.createElement('option');
    option.value = category;
    option.textContent = category;
    categoryFilter.appendChild(option);
  });
}

async function init() {
  try {
    const response = await fetch('projects.json');
    if (!response.ok) throw new Error('Ошибка загрузки проектов');
    projects = await response.json();
    initCategories(projects);
    renderCards(projects);
  } catch (error) {
    emptyState.textContent = 'Не удалось загрузить проекты. Попробуйте позже.';
    emptyState.classList.remove('hidden');
  }
}

categoryFilter.addEventListener('change', applyFilters);
budgetFilter.addEventListener('input', applyFilters);
resetBtn.addEventListener('click', () => {
  categoryFilter.value = 'all';
  budgetFilter.value = '';
  renderCards(projects);
});

init();

const roleSearch = document.querySelector("#role-search");
const cityFilter = document.querySelector("#city-filter");
const resetButton = document.querySelector("#reset-filters");
const emptyResetButton = document.querySelector("#empty-reset");
const jobList = document.querySelector("#job-list");
const emptyState = document.querySelector("#empty-state");
const feedMessage = document.querySelector("#feed-message");
const resultCount = document.querySelector("#result-count");
const totalCount = document.querySelector("#total-count");

let latestRequest = 0;
let searchTimer;

function formatDate(value) {
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return value || "Recently";
  return new Intl.DateTimeFormat("en-IN", {
    day: "numeric",
    month: "short",
  }).format(date);
}

function makeJobCard(job) {
  const card = document.createElement("article");
  card.className = "job-card";

  const top = document.createElement("div");
  top.className = "job-card-top";

  const companyMark = document.createElement("span");
  companyMark.className = "company-mark";
  companyMark.textContent = (job.company || "?").trim().charAt(0).toUpperCase();
  companyMark.setAttribute("aria-hidden", "true");

  const posted = document.createElement("span");
  posted.className = "posted-date";
  posted.textContent = `Posted ${formatDate(job.posted_on)}`;

  top.append(companyMark, posted);

  const title = document.createElement("h3");
  title.className = "job-title";
  title.textContent = job.title;

  const company = document.createElement("p");
  company.className = "company-name";
  company.textContent = job.company;

  const details = document.createElement("div");
  details.className = "job-details";

  const city = document.createElement("span");
  city.className = "detail-pill";
  city.innerHTML = '<span aria-hidden="true">⌖</span>';
  city.append(document.createTextNode(job.city));

  const experience = document.createElement("span");
  experience.className = "detail-pill experience-pill";
  experience.textContent = job.experience;
  details.append(city, experience);

  const footer = document.createElement("div");
  footer.className = "job-card-footer";

  const badge = document.createElement("span");
  badge.className = "fresher-badge";
  badge.innerHTML = '<span aria-hidden="true">✳</span> FRESHER FRIENDLY';

  const apply = document.createElement("a");
  apply.className = "apply-link";
  apply.href = job.url;
  apply.target = "_blank";
  apply.rel = "noopener noreferrer";
  apply.textContent = "View role";
  apply.setAttribute("aria-label", `View ${job.title} at ${job.company}`);

  footer.append(badge, apply);
  card.append(top, title, company, details, footer);
  return card;
}

function showJobs(jobs) {
  const cards = jobs.map(makeJobCard);
  jobList.replaceChildren(...cards);
  emptyState.hidden = jobs.length > 0;
  resultCount.textContent = `${jobs.length} ${jobs.length === 1 ? "role" : "roles"}`;
}

function populateCities(jobs) {
  const cities = [...new Set(jobs.map((job) => job.city))].sort((a, b) => a.localeCompare(b));
  for (const city of cities) {
    const option = document.createElement("option");
    option.value = city;
    option.textContent = city;
    cityFilter.append(option);
  }
}

async function loadJobs() {
  const requestId = ++latestRequest;
  const params = new URLSearchParams();
  if (cityFilter.value) params.set("city", cityFilter.value);
  if (roleSearch.value.trim()) params.set("q", roleSearch.value.trim());

  feedMessage.hidden = true;
  emptyState.hidden = true;
  resultCount.textContent = "Updating roles…";

  try {
    const query = params.toString();
    const response = await fetch(query ? `/jobs?${query}` : "/jobs", {
      headers: { Accept: "application/json" },
    });
    if (!response.ok) throw new Error(`Request failed (${response.status})`);
    const jobs = await response.json();
    if (requestId !== latestRequest) return;

    if (requestId === 1) {
      populateCities(jobs);
      totalCount.textContent = jobs.length;
    }
    showJobs(jobs);
  } catch (error) {
    if (requestId !== latestRequest) return;
    jobList.replaceChildren();
    emptyState.hidden = true;
    resultCount.textContent = "Could not load roles";
    feedMessage.textContent = `${error.message}. Check that the job feed server is running, then try again.`;
    feedMessage.hidden = false;
  }
}

function scheduleSearch() {
  window.clearTimeout(searchTimer);
  searchTimer = window.setTimeout(loadJobs, 220);
}

function clearFilters() {
  roleSearch.value = "";
  cityFilter.value = "";
  loadJobs();
  roleSearch.focus();
}

roleSearch.addEventListener("input", scheduleSearch);
cityFilter.addEventListener("change", loadJobs);
resetButton.addEventListener("click", clearFilters);
emptyResetButton.addEventListener("click", clearFilters);

loadJobs();

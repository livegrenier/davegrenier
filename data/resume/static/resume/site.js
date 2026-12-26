// On paper every job is open.
const jobs = [...document.querySelectorAll(".job")];
let closed = [];

addEventListener("beforeprint", () => {
  closed = jobs.filter((job) => !job.open);
  closed.forEach((job) => (job.open = true));
});
addEventListener("afterprint", () => closed.forEach((job) => (job.open = false)));

// The menu on phones closes after a choice.
const menu = document.querySelector(".menu");
menu.addEventListener("click", (event) => {
  if (event.target.closest("a")) menu.open = false;
});

const form = document.getElementById("register");
const fields = ["name", "mail", "phone", "seats"];
let busy = false;

function check(values) {
  const errors = {};
  if (!values.name) errors.name = "Enter your name.";
  if (!/^[^@\s]+@[^@\s]+$/.test(values.mail)) {
    errors.mail = "Enter a mail address with an @, such as kim@example.com.";
  }
  if (values.phone.replace(/\D/g, "").length < 6) {
    errors.phone = "Enter a phone number with at least 6 digits.";
  }
  if (!/^[1-4]$/.test(values.seats)) errors.seats = "Enter a number from 1 to 4.";
  return errors;
}

function show(errors) {
  for (const field of fields) {
    const message = errors[field] ?? "";
    document.getElementById(`${field}-error`).textContent = message;
    form.elements[field].setAttribute("aria-invalid", String(message !== ""));
  }
  const first = fields.find((field) => errors[field]);
  if (first) form.elements[first].focus();
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (busy) return;
  const values = {};
  for (const field of fields) values[field] = form.elements[field].value.trim();
  const errors = check(values);
  show(errors);
  if (Object.keys(errors).length > 0) return;
  busy = true;
  try {
    const answer = await fetch(form.action, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(values),
    });
    if (answer.status === 422) {
      show((await answer.json()).errors);
    } else if (answer.ok) {
      form.hidden = true;
      const done = document.getElementById("done");
      done.hidden = false;
      done.focus();
    } else {
      show({ name: "The server has a problem. Please try again later." });
    }
  } catch {
    show({ name: "The server cannot be reached. Please try again." });
  } finally {
    busy = false;
  }
});

// An error disappears as soon as the value is correct.
form.addEventListener("input", (event) => {
  const { name, value } = event.target;
  const error = document.getElementById(`${name}-error`);
  if (error.textContent && !check({ name: "", mail: "", phone: "", seats: "", [name]: value.trim() })[name]) {
    error.textContent = "";
    event.target.setAttribute("aria-invalid", "false");
  }
});

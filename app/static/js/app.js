const input = document.getElementById("imagenes-input");
const preview = document.getElementById("preview-container");

if (input && preview) {
  input.addEventListener("change", () => {
    preview.innerHTML = "";
    Array.from(input.files).forEach((file) => {
      const img = document.createElement("img");
      img.src = URL.createObjectURL(file);
      img.alt = file.name;
      preview.appendChild(img);
    });
  });
}

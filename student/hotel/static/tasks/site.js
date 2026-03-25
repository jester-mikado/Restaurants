const snapContainer = document.querySelector("[data-snap-scroll]");

if (snapContainer) {
    const sections = Array.from(snapContainer.querySelectorAll(".snap-section"));
    let snapping = false;

    window.addEventListener(
        "wheel",
        (event) => {
            if (window.innerWidth < 900 || snapping) {
                return;
            }

            const activeIndex = sections.findIndex((section) => {
                const rect = section.getBoundingClientRect();
                return rect.top >= -60 && rect.top < window.innerHeight / 2;
            });

            if (activeIndex === -1) {
                return;
            }

            const direction = event.deltaY > 0 ? 1 : -1;
            const nextSection = sections[activeIndex + direction];
            if (!nextSection) {
                return;
            }

            event.preventDefault();
            snapping = true;
            nextSection.scrollIntoView({ behavior: "smooth", block: "start" });
            window.setTimeout(() => {
                snapping = false;
            }, 700);
        },
        { passive: false }
    );
}

const itemCards = document.querySelectorAll("[data-item-card]");
const hiddenHolder = document.querySelector("#selected-items-holder");
const countLabel = document.querySelector("[data-selected-count]");

if (itemCards.length && hiddenHolder && countLabel) {
    const selectedItems = new Set();

    const syncSelection = () => {
        hiddenHolder.innerHTML = "";
        selectedItems.forEach((id) => {
            const input = document.createElement("input");
            input.type = "hidden";
            input.name = "selected_items";
            input.value = id;
            hiddenHolder.appendChild(input);
        });
        countLabel.textContent = `${selectedItems.size} item${selectedItems.size === 1 ? "" : "s"}`;
    };

    itemCards.forEach((card) => {
        const itemId = card.dataset.itemId;
        const addButton = card.querySelector("[data-add-button]");
        const removeButton = card.querySelector("[data-remove-button]");

        addButton?.addEventListener("click", () => {
            selectedItems.add(itemId);
            card.classList.add("is-selected");
            addButton.textContent = "Added";
            addButton.disabled = true;
            syncSelection();
        });

        removeButton?.addEventListener("click", () => {
            selectedItems.delete(itemId);
            card.classList.remove("is-selected");
            addButton.textContent = "Add";
            addButton.disabled = false;
            syncSelection();
        });
    });

    syncSelection();
}

const toggleFormButton = document.querySelector("[data-toggle-form]");
const formPanel = document.querySelector("[data-form-panel]");

if (toggleFormButton && formPanel) {
    toggleFormButton.addEventListener("click", () => {
        formPanel.classList.toggle("is-open");
    });
}

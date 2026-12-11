const menuButton = document.querySelector('.sidebar-menu-toggle');

if (menuButton) {
    const mobileLayout = window.matchMedia('(max-width: 760px)');

    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.hidden = false;

    menuButton.addEventListener('click', () => {
        const isOpen = menuButton.getAttribute('aria-expanded') === 'true';
        menuButton.setAttribute('aria-expanded', String(!isOpen));
    });

    menuButton.parentElement.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && mobileLayout.matches && menuButton.getAttribute('aria-expanded') === 'true') {
            menuButton.setAttribute('aria-expanded', 'false');
            menuButton.focus();
        }
    });
}

const orderForm = document.querySelector('[data-order-form]');

if (orderForm) {
    const lines = orderForm.querySelector('[data-order-lines]');
    const template = orderForm.querySelector('[data-order-line-template]');
    const addLine = orderForm.querySelector('[data-add-order-line]');
    const total = orderForm.elements.namedItem('thiet-bi-TOTAL_FORMS');
    const maximum = Number(orderForm.elements.namedItem('thiet-bi-MAX_NUM_FORMS').value);

    addLine.hidden = false;
    addLine.disabled = Number(total.value) >= maximum;
    addLine.addEventListener('click', () => {
        const index = Number(total.value);
        if (index >= maximum) {
            return;
        }

        const newLine = template.content.cloneNode(true);
        for (const element of newLine.querySelectorAll('[id], [name], [for], [aria-describedby]')) {
            for (const attribute of ['id', 'name', 'for', 'aria-describedby']) {
                const value = element.getAttribute(attribute);
                if (value?.includes('__prefix__')) {
                    element.setAttribute(attribute, value.replaceAll('__prefix__', String(index)));
                }
            }
        }
        lines.append(newLine);
        total.value = String(index + 1);
        addLine.disabled = index + 1 >= maximum;
        lines.lastElementChild.querySelector('select').focus();
    });
}

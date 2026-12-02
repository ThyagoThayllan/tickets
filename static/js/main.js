$(function () {
    const SPINNER_HTML = `
        <span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
    `;

    // Prevents double submission and shows progress while the request is running
    $('form').on('submit', function () {
        const $submitButton = $(this).find('button[type="submit"]');

        $submitButton.prop('disabled', true).prepend(SPINNER_HTML);
    });

    // Restores the buttons when the user comes back with the browser "back" button
    $(window).on('pageshow', function () {
        $('form button[type="submit"]').prop('disabled', false).find('.spinner-border').remove();
    });
});

from django.forms import CheckboxInput
from django.forms import Form


class BaseForm(Form):
    """Base of every form in the project: applies the Bootstrap classes to the widgets."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            css_class = (
                'form-check-input' if isinstance(field.widget, CheckboxInput) else 'form-control'
            )

            self._add_css_class(field.widget, css_class)

    @staticmethod
    def _add_css_class(widget, css_class):
        existing_classes = widget.attrs.get('class', '')

        if css_class not in existing_classes.split():
            widget.attrs['class'] = f'{existing_classes} {css_class}'.strip()

    def is_valid(self):
        is_form_valid = super().is_valid()

        for field_name in self.errors:
            if field_name in self.fields:
                self._add_css_class(self.fields[field_name].widget, 'is-invalid')

        return is_form_valid

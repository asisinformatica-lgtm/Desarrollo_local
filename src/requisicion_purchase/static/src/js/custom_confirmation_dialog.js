/** @odoo-module **/

import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { useState } from "@odoo/owl";
import { patch } from "@web/core/utils/patch";

// Agregamos la nueva prop: options
ConfirmationDialog.props = {
    ...ConfirmationDialog.props,
    options: { type: Array, optional: true },
};

patch(ConfirmationDialog.prototype, {
    setup() {
        super.setup();
        this.state = useState({
            selectedOption: null,
        });
    },

    onOptionChange(ev) {
        this.state.selectedOption = ev.target.value;
    },

    async execButton(callback) {
        if (this.isProcess) return;
        this.setButtonsDisabled(true);
        let returnValue = this.state.selectedOption;
        if (callback) {
            let shouldClose;
            try {
                shouldClose = await callback(returnValue);
            } catch (e) {
                this.props.close();
                throw e;
            }
            if (shouldClose === false) {
                this.setButtonsDisabled(false);
                return returnValue;
            }
        }
        this.props.close();
        return returnValue;
    },

    async _confirm() {
        const selectedOption = await this.execButton(this.props.confirm);
        return selectedOption;
    }
});

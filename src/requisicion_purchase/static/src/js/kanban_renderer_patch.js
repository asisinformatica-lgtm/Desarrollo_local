/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { KanbanRenderer } from "@web/views/kanban/kanban_renderer";
import { _t } from "@web/core/l10n/translation";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { useService } from "@web/core/utils/hooks";

patch(KanbanRenderer.prototype, {
    setup() {
        super.setup();
        this.dialogService = useService("dialog");
    },

    async sortRecordDrop(dataRecordId, dataGroupId, { element, parent, previous }) {
        element.classList.remove("o_record_draggable");

        if (
            !this.props.list.isGrouped ||
            parent.classList.contains("o_kanban_hover") ||
            parent.dataset.id === element.parentElement.dataset.id
        ) {
            if (parent && parent.classList) {
                parent.classList.remove("o_kanban_hover");
            }

            while (previous && !previous.dataset.id) {
                previous = previous.previousElementSibling;
            }

            const refId = previous ? previous.dataset.id : null;
            const targetGroupId = parent && parent.dataset.id;

            //  Obtener el nombre de la etapa destino desde el DOM
            let targetStageName = "";
            if (parent && parent.querySelector('.o_kanban_header_title')) {
                targetStageName = parent.querySelector('.o_kanban_header_title').textContent.trim().toUpperCase();
            }
            console.log("🎯 Etapa destino detectada:", targetStageName);

            //  Mostrar solo si es etapa HECHA
            if (targetStageName === "HECHA") {
                this.dialogService.add(ConfirmationDialog, {
                    title: _t("Finalizar Proyecto"),
                    body: _t("¿Está completamenteo seguro que estan todos los datos correctos?"),
                    options: ["Completada", "Bloqueada", "Requiere revisión"],

                    confirm: (selectedReason) => {
                        if (selectedReason) {
                            console.log("✅ Usuario seleccionó razón:", selectedReason);
                            this.props.list.moveRecord(dataRecordId, dataGroupId, refId, targetGroupId);
                        }
                    },

                    cancel: () => {
                        console.log("❌ Movimiento cancelado por el usuario.");
                    },
                });
            } else {
                // Si no es HECHA, mover normalmente
                this.props.list.moveRecord(dataRecordId, dataGroupId, refId, targetGroupId);
            }
        }

        element.classList.add("o_record_draggable");
    },
});



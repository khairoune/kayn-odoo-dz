/** KAYN Support : bouton « Signaler à KAYN » dans la fenêtre d'erreur d'Odoo. */
import { ErrorDialog } from "@web/core/errors/error_dialogs";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { browser } from "@web/core/browser/browser";

patch(ErrorDialog.prototype, {
    setup() {
        super.setup(...arguments);
        this.kaynAction = useService("action");
    },
    kaynReport() {
        const errorText = [
            this.props.name,
            this.props.message,
            this.contextDetails,
            this.traceback || this.props.traceback,
        ].filter(Boolean).join("\n\n");
        this.props.close();
        this.kaynAction.doAction({
            type: "ir.actions.act_window",
            name: "Signaler un problème",
            res_model: "kayn.support.ticket",
            views: [[false, "form"]],
            target: "current",
            context: {
                default_category: "error",
                default_error_text: errorText,
                default_url: browser.location.href,
                default_description: this.props.message || "",
            },
        });
    },
});

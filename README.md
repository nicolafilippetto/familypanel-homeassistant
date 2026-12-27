# Family Panel per Home Assistant

![Family Panel](custom_components/familypanel/brand/icon.png)

Tiene una lista di Home Assistant uguale alla lista della spesa della tua famiglia su [Family Panel](https://www.familypanel.it), nei due sensi.

Con la **lista della spesa di Alexa**: dici «Alexa, aggiungi il latte alla lista della spesa» e lo trovi su Family Panel; lo spunti lì e sparisce anche da Alexa. Va bene anche qualunque altra lista di «Liste di attività».

## Cosa serve

- un account su Family Panel;
- Home Assistant 2026.11 o più recente;
- per Alexa, una lista di Alexa già visibile in «Liste di attività», per esempio con [Alexa Media Player](https://github.com/alandtse/alexa_media_player).

## Installazione

[![Apri nel Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=nicolafilippetto&repository=familypanel-homeassistant&category=integration)

1. Premi il pulsante qui sopra, oppure vai in **Impostazioni → Marketplace → Aggiungi da un collegamento** e incolla l'indirizzo di questa pagina. Poi **Installa**.
2. In **Impostazioni → Dispositivi e servizi** aggiungi **Family Panel**.
3. Incolla il tuo codice personale (su Family Panel: **Profilo → Spesa con la voce → Copia il mio codice**) e scegli la lista.

## Come si comporta

- La prima volta le due liste si uniscono: non si cancella niente.
- Quello che cambia in Home Assistant arriva subito; quello che cambia su Family Panel arriva entro 5 minuti.
- Quello che togli da Home Assistant su Family Panel risulta «preso», così uno sbaglio si rimedia con un tocco.
- Si usa la famiglia attiva su Family Panel al primo passaggio, e resta quella. Per cambiarla: **Profilo → Riparti da capo**.
- Se generi un codice nuovo, Home Assistant ti chiede di aggiornarlo.

## Dati

Home Assistant manda a familypanel.it solo il nome delle voci, il loro codice interno e se sono già state prese: niente note né scadenze. È sempre Home Assistant a chiamare, quindi non serve aprire la rete di casa.

## In English

Keeps a Home Assistant to-do list (for example the Alexa shopping list) equal to the shopping list of your family on Family Panel, both ways. Install it from the Marketplace, add the **Family Panel** integration, paste your personal code and pick the list. Family Panel itself is in Italian.

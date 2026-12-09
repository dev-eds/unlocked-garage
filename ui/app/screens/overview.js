// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, NumberField, Row, Section } from './../components.js';
import { T, bytes, money, num, when } from './../lib.js';

const moneyWho = item => item.inv === 1 ? T('Jason') : T('Lucia');
const moneyLabel = item => item.kind === 'bank' ? T('Bank account') + ' (' + moneyWho(item) + ')'
  : item.kind === 'savings' ? T('Family Savings') + ' (' + moneyWho(item) + ')'
  : item.kind === 'stash' ? T('Bed stash') + ' (' + moneyWho(item) + ')'
  : item.kind === 'pending' ? T('BuckMe pending') + ' (' + moneyWho(item) + ')'
  : item.inv === 1 ? T('Jason\u2019s cash') : T('Lucia\u2019s cash');

export function OverviewScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const world = useResource('world', '/api/world?file=' + file);
  const comp = useResource('completion', '/api/completion?file=' + file);
  const sl = s.slotInfo;
  const items = sl?.items || [];
  const bank = items.find(x => x.kind === 'bank');
  const cash = items.filter(x => x.kind === 'cash');
  const moneyCur = it => s.draft.money[it.inv + ':' + it.idx]?.newValue ?? it.value;
  const ck = comp.data?.checklist?.overall;
  const lucia = world.data?.levels?.characters?.find(x => x.key === 'lucia');
  const jason = world.data?.levels?.characters?.find(x => x.key === 'jason');
  return html`<${Section} title="YOUR SAVE AT A GLANCE" blurb="The open save, who it was saved as, the money each character carries, and what has already been changed. Pick anything on the left to edit it."
    actions=${html`<${Button} variant="small" onClick=${() => s.go('send')}>${T('Save back')}<//>`}>
    <${Group} title=${T('THE OPEN SAVE')}>
      <${Row} label=${/sce_sdmemory/i.test(s.slot || '') ? T('Autosave') : T('Manual save')} sub=${sl?.subtitle || ''}
        desc=${T('The story save your edits apply to. Its original is kept in this download, ready to put back.')}
        value=${sl?.savedAt ? when(sl.savedAt) : ''} tag=${sl?.modified ? 'caution' : null} />
      <${Row} label=${T('Size')} desc=${T('The decrypted save. The Autosave has a 2,080,000-byte limit for a send-back.')}
        value=${sl ? bytes(sl.size) + (sl.sizeLimit ? ' / ' + bytes(sl.sizeLimit) : '') : ''} />
      <${Row} label=${T('Edits waiting')} desc=${T('Changes picked here but not saved yet. Save edits applies them to the original save.')}
        value=${s.count ? num(s.count) : T('None')} tag=${s.count ? 'caution' : null}>
        <${Button} variant="small primary" onClick=${s.saveEdits} disabled=${!s.count || s.busy}>${T('Save edits')}<//>
      <//>
    <//>
    <${Group} title=${T('MONEY')}>
      <${Row} label=${T('Bank account')} desc=${T('What the bank\u2019s own money boxes hold at this point in the story. Shops spend from here.')}
        value=${bank ? money(moneyCur(bank)) : T('None')} onClick=${() => s.go('money')} />
      ${cash.map(x => html`<${Row} key=${x.inv} label=${x.inv === 1 ? T('Jason\u2019s cash') : T('Lucia\u2019s cash')}
        desc=${T('The money the character carries, up to $20,000.')} value=${money(moneyCur(x))} onClick=${() => s.go('money')} />`)}
      <${Row} label=${T('Change money')} desc=${T('Set the bank, Family Savings and each character\u2019s cash.')} value=${T('Open')} onClick=${() => s.go('money')} />
    <//>
    <${Group} title=${T('PROGRESS')}>
      <${Row} label=${T('100% completion')} desc=${T('The figure the game\u2019s own Progress screen reads. The Completion tab sets the checklist behind it.')}
        value=${ck ? (ck.computed ?? ck.stored ?? 0).toFixed(2) + '%' : (comp.loading ? T('Loading\u2026') : '')} onClick=${() => s.go('completion')} />
      ${lucia ? html`<${Row} label=${T('Lucia')} desc=${T('Lucia\u2019s strength, cardio and focus levels.')}
        value=${[lucia.levels?.muscle?.value, lucia.levels?.cardio?.value, lucia.levels?.focus?.value].map(x => num(x)).join(' / ')} onClick=${() => s.go('world')} />` : null}
      ${jason ? html`<${Row} label=${T('Jason')} desc=${T('Jason\u2019s strength, cardio and focus levels.')}
        value=${[jason.levels?.muscle?.value, jason.levels?.cardio?.value, jason.levels?.focus?.value].map(x => num(x)).join(' / ')} onClick=${() => s.go('world')} />` : null}
    <//>
    ${sl?.changes?.length ? html`<${Group} title=${T('SAVED CHANGES')}>
      ${sl.changes.slice(0, 20).map((c, i) => html`<${Row} key=${i} label=${c.label || c.kind || T('Change')}
        value=${c.from != null && c.to != null ? `${c.from} \u2192 ${c.to}` : (c.to != null ? String(c.to) : '')} />`)}
      <${Row} label=${T('Send these back')} desc=${T('Saved edits are ready to go back to the PS5.')} value=${T('Save back')} onClick=${() => s.go('send')} />
    <//>` : null}
  <//>`;
}

export function MoneyScreen() {
  const s = useStore();
  const rank = {bank: 0, savings: 1, cash: 2, stash: 3, pending: 4};
  const items = [...(s.slotInfo?.items || [])].sort((a, b) => (rank[a.kind] ?? 9) - (rank[b.kind] ?? 9) || a.inv - b.inv);
  const d = s.draft.money;
  const cur = it => d[it.inv + ':' + it.idx]?.newValue ?? it.value;
  const set = (it, v) => s.setters.setMoney(it, v);
  const maxAll = () => items.forEach(it => set(it, it.max));
  const desc = it => it.kind === 'bank'
    ? T('What the bank\u2019s own money boxes hold at this point in the story. Any bank edit makes the money spendable. Experimental extra stacks are not written here.')
    : it.kind === 'savings'
      ? T('Family Savings, up to about $2,000,000. It keeps its own money boxes and shows in BuckMe.')
      : it.kind === 'stash'
        ? T('The safehouse bed stash, up to $200,000. Experimental: a save that has never shown one gets the boxes it needs.')
        : it.kind === 'pending'
          ? T('BuckMe pending deposits: money queued to clear into checking. Experimental beyond the normal limit.')
          : T('The money this character carries, up to $20,000. It is spent first in shops.');
  return html`<${Section} title="MONEY" blurb="Set the bank, Family Savings and each character\u2019s cash to what the game allows. Nothing is bought and no money is spent."
    actions=${html`<${Button} variant="small" onClick=${maxAll}>${T('Max all money')}<//>`}>
    <${Group} title=${T('ACCOUNTS')}>
      ${items.length ? items.map(it => html`<${Row} key=${it.inv + ':' + it.idx} label=${moneyLabel(it)}
        sub=${it.kind === 'bank' && it.tier ? T('BuckMe') + ' ' + it.tier : ''}
        desc=${desc(it)} tag=${it.experimental ? 'experimental' : null}>
        <${Button} variant="small" onClick=${() => set(it, it.max)} disabled=${cur(it) >= it.max}>${T('Max')}<//>
        <${NumberField} value=${cur(it)} min=${0} max=${it.max} step=${1} width=${104} prefix="$"
          onChange=${v => set(it, v)} />
      <//>`) : html`<${Row} label=${T('No money rows in this save')} desc=${T('This save has no bank, savings or cash rows Unlocked Garage can read.')} value=${''} />`}
    <//>
    <${Group} title=${T('HOW MONEY EDITS WORK')}>
      <${Row} label=${T('Nothing is bought')} desc=${T('Money is written into the save as if the game had saved it there. No purchase counters move.')} value=${''} />
      <${Row} label=${T('The bank has a limit')} desc=${T('The bank goes up to what its own boxes hold at your point in the story, because shops spend from those boxes. Family Savings goes higher.')} value=${T('Story')} tag="tested" />
      <${Row} label=${T('Experimental amounts')} desc=${T('Extra $85,000 stacks and larger BuckMe pending deposits are experimental: the game may not let you spend them. They are not offered in this first version of the new editor.')} value=${T('Off')} tag="experimental" />
    <//>
  <//>`;
}

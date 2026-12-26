# Components to add by hand

For Stitch, Stage File, JavaScript and lookups, which the step library can't build. First try to redesign without them. If that fails, let the library
finish and test the supported part, then give the person a numbered recipe.

**A recipe step names** the action and where it goes, its name, every field with its exact value, and how to see that it worked. Deactivate the integration
before editing it, activate it afterwards, and run every test again, because the library's tests covered the version before the change.

## Contents
Do you need JavaScript? · Stitch · Stage File · JavaScript · Lookup

## Do you need JavaScript?

| Wish | Native way |
|---|---|
| A verdict from several values | Switch, narrowest condition first |
| Sum, count, join, filter | `sum()`, `count()`, `string-join()`, a predicate inside the expression |
| Clean or cut text, dates | `replace()`, `substring()`, `normalize-space()`, `xs:date()`, `current-date()` |
| Reshape one message into another | a map with a repeated row |
| Add up while looping | a text variable changed in the loop |

JavaScript is justified for real parsing, for matching between two lists with many rules, or for a tested library that exists already. If that is most of the integration,
say that this method doesn't fit it. The `oic-skill` skill, when it is installed, describes the older design with the logic in JavaScript in depth.

## Stitch

Changes part of a complex variable. Assign can't do that.
- Oracle documents three operations: **Assign** (overwrites), **Append** (adds to the end of a repeating element), **Remove** (all of a repeating element, unless an index or predicate says
  which).
- Statements run in order. Copy a whole element before changing something inside it.
- Append needs a repeating target.
- Assigning one whole root variable to another was refused in practice. Assign at the level of the list inside it.
- `integrations-user/build-complex-assignments-stitch-action.html`

## Stage File

Turns text or a file into a typed variable. Use **Read Entire File**:

| Source | File reference | Contents |
|---|---|---|
| JSON text, for example from JavaScript | `decodeBase64ToReference(encodeBase64(<text>))` | Sample JSON document |
| Base64 XML, for example BI Publisher's `reportBytes` | the `reportBytes` element itself | Sample XML document |

Fill every list in the sample with at least one entry, and put decimals before whole numbers, because OIC takes the type from what it sees first.

## JavaScript

What Oracle's pages say: a call may take 15 seconds, and it can't reach the network, disk or threads. They don't name the engine. In practice the following was
needed:

```javascript
/** @param {string} status @returns {string} verdict */
function acme_verdict(status) {
  var _ret;
  if (status === null || status === '') {
    _ret = 'MISSING';
    return _ret;
  }
  _ret = 'OK';
  return _ret;
}
```
- Every declared function returns one named variable, `_ret`. Otherwise OIC may not offer the output.
- ES5 only: `var`, no arrow functions, no template literals, no trailing commas.
- Return text. For flags return `'true'` or `'false'`, and compare them as text in a Switch.
- Prefix function names per project. Run `node --check` before uploading. It doesn't find ES6 syntax, so look for that too.

**A changed library that seems to do nothing** is usually still bound to its old version. In this order: confirm the new function shows in the library, save the library,
deactivate the integration, open and save each JavaScript action (needed when parameters changed), reload the designer fully, activate.

`integrations-user/import-library-file.html`, `integrations-user/add-javascript-action.html`

## Lookup

Create it in the console or with `oic-rest-api` (`POST lookups`), then edit the map or assign by hand:
`dvm:lookupValue('LOOKUP', 'sourceColumn', value, 'targetColumn', 'default')`. Choose a default that shows a missing value, such as `'UNMAPPED'`, rather than an empty one.

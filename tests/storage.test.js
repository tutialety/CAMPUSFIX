import test from 'node:test';import assert from 'node:assert/strict';import {load} from '../core.js';
test('TDD-01 rechaza almacenamiento que no es una lista',()=>assert.throws(()=>load({getItem:()=>'{"id":1}'}),/Almacenamiento inválido/));

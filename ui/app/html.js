// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// React + htm without a build step: React and htm are vendored under ui/vendor and loaded in index.html.
const React = window.React;
export const html = window.htm.bind(React.createElement);
export const {
  Fragment, createContext, createElement, useCallback, useContext, useEffect, useMemo, useRef, useState,
} = React;

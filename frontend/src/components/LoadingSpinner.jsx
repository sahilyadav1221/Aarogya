import React from "react";

export default function LoadingSpinner({ size = 2 }) {
  const px = `${size}rem`;
  return (
    <div className="flex items-center justify-center">
      <div
        className="animate-spin rounded-full border-b-2 border-primary"
        style={{ height: px, width: px, borderWidth: "3px" }}
      />
    </div>
  );
}
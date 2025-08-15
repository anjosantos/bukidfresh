import React from "react";

import ButtonGroup from "react-bootstrap/ButtonGroup";
import DropdownButton from "react-bootstrap/DropdownButton";
import Dropdown from "react-bootstrap/Dropdown";

import commonStyles from "../../constants/styles/CommonStyles";

export default function MultipleQuantitySelector({
  subtractQty,
  addQty,
  quantity,
  quantityType,
  disabled,
  limit,
}) {
  let singleText = "pc";
  let pluralText = "pcs";
  if (quantityType === "pack") {
    singleText = "pack";
    pluralText = "packs";
  }
  return (
    <DropdownButton
      as={ButtonGroup}
      style={commonStyles.defaultMarginBotttom}
      title="Add More"
      className="w-100"
      size="sm"
      variant="gray"
    >
      <Dropdown.Item onClick={disabled ? null : () => subtractQty(10)}>
        Remove 10 {pluralText}
      </Dropdown.Item>
      <Dropdown.Item onClick={disabled ? null : () => subtractQty(5)}>
        Remove 5 {pluralText}
      </Dropdown.Item>
      <Dropdown.Item
        onClick={
          limit
            ? limit == -1
              ? addQty
              : limit <= quantity
              ? null
              : disabled
              ? null
              : addQty
            : addQty
        }
      >
        Add 5 {pluralText}
      </Dropdown.Item>
      <Dropdown.Item
        onClick={
          limit
            ? limit == -1
              ? addQty
              : limit <= quantity
              ? null
              : disabled
              ? null
              : addQty
            : addQty
        }
      >
        Add 10 {pluralText}
      </Dropdown.Item>
    </DropdownButton>
  );
}

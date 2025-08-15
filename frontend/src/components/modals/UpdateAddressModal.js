import React, { Component } from "react";
import { connect } from "react-redux";

import ReactModal from "react-bootstrap/Modal";
import Button from "react-bootstrap/Button";

import { getUserProfile } from "../../actions/AuthActions";
import { addNewAddress } from "../../actions/AccountActions";
import { hideAddressModal } from "../../actions/CoreActions";

export class UpdateAddressModal extends Component {
  constructor(props) {
    super(props);
    this.state = {
      customer: props.customer,
      hlbnumber: "",
      barangay: "",
      citymun: "",
      province: "Metro Manila",
      zipcode: "",
      status: 10,
      isLoading: false,
      hlbnumber_error: "",
      barangay_error: "",
      citymun_error: "",
      province_error: "",
      zipcode_error: "",
      non_field_errors: "",
      show: false,
      success: false
    };
  }

  componentDidMount() {
    const { show } = this.props;
    if (this.props.address) {
      this.setState({
        hlbnumber: this.props.address.hlbnumber,
        barangay: this.props.address.barangay,
        citymun: this.props.address.citymun,
        zipcode: this.props.address.zipcode
      });
    }
    this.setState({
      show
    });
  }

  componentDidUpdate = prevProps => {
    if (prevProps.show !== this.props.show) {
      this.setState({
        show: this.props.show
      });
    }
    if (prevProps.address !== this.props.address) {
      this.setState({
        hlbnumber: this.props.address.hlbnumber,
        barangay: this.props.address.barangay,
        citymun: this.props.address.citymun,
        zipcode: this.props.address.zipcode
      });
    }
  };

  onChange = e => {
    this.setState({
      [e.target.name]: e.target.value
    });
  };

  onSubmit = e => {
    e.preventDefault();
    this.setState({
      isLoading: true,
      hlbnumber_error: "",
      barangay_error: "",
      citymun_error: "",
      province_error: "",
      zipcode_error: "",
      non_field_errors: ""
    });
    const address = {
      customer: this.props.customer,
      hlbnumber: this.state.hlbnumber,
      barangay: this.state.barangay,
      citymun: this.state.citymun,
      province: this.state.province,
      zipcode: this.state.zipcode
    };
    addNewAddress(address, cb => {
      if (cb.status === 400) {
        Object.keys(cb.data).forEach((key, index) => {
          const errors = cb.data[key].join(" ");
          if (key === "non_field_errors") {
            this.setState({
              [key]: errors
            });
          } else {
            this.setState({
              [key + "_error"]: errors
            });
          }
        });
        this.setState({
          isLoading: false
        });
      } else {
        this.setState({
          hlbnumber: "",
          barangay: "",
          citymun: "",
          zipcode: "",
          isLoading: false,
          success: true
        });
        // this.refs.newAddressModalDismissBtn.click();
        this.props.getUserProfile();
      }
    });
  };

  handleClose = () => {
    this.setState({
      success: false
    });
    this.props.hideAddressModal();
  };

  render() {
    return (
      <ReactModal show={this.state.show} onHide={this.handleClose}>
        <ReactModal.Header closeButton>
          <ReactModal.Title>Update Address</ReactModal.Title>
        </ReactModal.Header>

        <form onSubmit={this.onSubmit}>
          <ReactModal.Body>
            <div className="form-group">
              <input
                type="text"
                name="hlbnumber"
                className="form-control"
                placeholder="Building, Street, and etc..."
                onChange={this.onChange}
                value={this.state.hlbnumber}
              />
              {this.state.hlbnumber_error && (
                <small className="form-text text-danger">
                  {this.state.hlbnumber_error}
                </small>
              )}
            </div>
            <div className="form-group">
              <input
                type="text"
                name="barangay"
                className="form-control"
                placeholder="Barangay"
                onChange={this.onChange}
                value={this.state.barangay}
              />
              {this.state.barangay_error && (
                <small className="form-text text-danger">
                  {this.state.barangay_error}
                </small>
              )}
            </div>
            <div className="form-group">
              <select
                className="form-control"
                value={this.state.citymun}
                onChange={e => {
                  this.setState({ citymun: e.target.value });
                }}
              >
                <option value="" disabled>
                  City
                </option>
                <option value="Bacoor West District 1">
                  Bacoor West District 1
                </option>
                <option value="Las Piñas">Las Piñas</option>
                <option value="Makati">Makati</option>
                <option value="Manila">Manila</option>
                <option value="Marikina">Marikina</option>
                <option value="Mandaluyong">Mandaluyong</option>
                <option value="Muntinlupa">Muntinlupa</option>
                <option value="Parañaque">Parañaque</option>
                <option value="Pasay">Pasay</option>
                <option value="Pasig">Pasig</option>
                <option value="Pateros">Pateros</option>
                <option value="Quezon City District 1">
                  Quezon City District 1
                </option>
                <option value="Quezon City District 3">
                  Quezon City District 3
                </option>
                <option value="Quezon City District 4">
                  Quezon City District 4
                </option>
                <option value="San Juan">San Juan</option>
                <option value="Taguig">Taguig</option>
              </select>
              {this.state.citymun_error && (
                <small className="form-text text-danger">
                  {this.state.citymun_error}
                </small>
              )}
            </div>
            <div className="form-group">
              <input
                type="text"
                name="zipcode"
                className="form-control"
                placeholder="Zip Code"
                onChange={this.onChange}
                value={this.state.zipcode}
              />
              {this.state.zipcode_error && (
                <small className="form-text text-danger">
                  {this.state.zipcode_error}
                </small>
              )}
            </div>
            {this.state.non_field_errors && (
              <small className="form-text text-danger">
                {this.state.non_field_errors}
              </small>
            )}
            {this.state.success && (
              <small className="form-text text-success">
                New Address Successfully Created!
              </small>
            )}
          </ReactModal.Body>
          <ReactModal.Footer>
            <Button
              variant="secondary"
              onClick={this.handleClose}
              ref="newAddressModalDismissBtn"
            >
              Cancel
            </Button>
            <button type="submit" className="btn btn-primary">
              {this.state.isLoading ? (
                <div>
                  <span
                    className="spinner-border spinner-border-sm"
                    role="status"
                    aria-hidden="true"
                  />{" "}
                  Loading...
                </div>
              ) : (
                <span>Submit</span>
              )}
            </button>
          </ReactModal.Footer>
        </form>
      </ReactModal>
    );
  }
}

const mapPropsToState = state => ({
  show: state.coreReducer.showAddressModal,
  customer: state.auth.user.id
});

export default connect(
  mapPropsToState,
  { getUserProfile, hideAddressModal }
)(UpdateAddressModal);

import React from 'react';

// Day 3 fills this page: runs paused before the risky action, with Approve / Reject / Edit.
export default function ManagerQueue() {
  return (
    <div className="card">
      <h2>Approval queue</h2>
      <p>Unlocks on Day 3. Runs that want to take the risky action from your project.yaml will wait here for a manager.</p>
    </div>
  );
}

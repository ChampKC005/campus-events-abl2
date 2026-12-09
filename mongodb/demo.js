const demoDb = db.getSiblingDB("campus_events_abl_demo");
const events = demoDb.getCollection("events");

const samples = [
  {
    _id: "demo-hackathon",
    name: "Hackathon",
    capacity: 8,
    registered: 8,
    venue: { name: "Innovation Lab" },
  },
  {
    _id: "demo-bridge-workshop",
    name: "Bridge Model Workshop",
    capacity: 21,
    registered: 0,
    venue: { name: "Robotics Lab" },
  },
];
const ids = samples.map(({ _id }) => _id);
const demoFilter = { _id: { $in: ids } };

print("1. Store two event documents with embedded venue details");
printjson(events.bulkWrite(samples.map((sample) => ({
  replaceOne: { filter: { _id: sample._id }, replacement: sample, upsert: true },
}))));

print("2. Find the workshop by name and display its embedded venue");
const workshop = events.findOne({ ...demoFilter, name: "Bridge Model Workshop" });
if (workshop?.venue?.name !== "Robotics Lab") {
  throw new Error("Workshop venue did not match the sample data.");
}
printjson(workshop);

print("3. Calculate remaining seats for each event");
const availability = events.aggregate([
  { $match: demoFilter },
  { $project: {
    _id: 0,
    name: 1,
    capacity: 1,
    registered: 1,
    seatsLeft: { $subtract: ["$capacity", "$registered"] },
  } },
  { $sort: { name: 1 } },
]).toArray();
if (availability.length !== 2 || availability[0].seatsLeft !== 21 || availability[1].seatsLeft !== 0) {
  throw new Error("Remaining seats did not match the sample data.");
}
printjson(availability);

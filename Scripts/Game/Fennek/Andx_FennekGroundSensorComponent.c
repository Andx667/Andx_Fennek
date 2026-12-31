[ComponentEditorProps(category: "Andx/Fennek", description: "Ground sensor station (BoSA): watches its surroundings and reports passing vehicles to its Fennek")]
class Andx_FennekGroundSensorComponentClass : Andx_CoreCarriedComponentClass
{
}

//! One vehicle the station is following
class Andx_FennekTrack
{
	IEntity m_Vehicle;
	vector m_vPosition;
	float m_fSpeed;
	int m_iMissed;
}

//! Station on the ground. Folded while it is carried, watching while it stands. Only the server watches.
class Andx_FennekGroundSensorComponent : Andx_CoreCarriedComponent
{
	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Model while it stands", params: "xob")]
	protected ResourceName m_sModel;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Folded model while it is carried", params: "xob")]
	protected ResourceName m_sPackedModel;

	[Attribute(defvalue: "150", desc: "Detects moving vehicles within this distance in metres (assumption, no published figure)")]
	protected float m_fRange;

	[Attribute(defvalue: "10000", desc: "Reports reach the vehicle within this distance in metres")]
	protected float m_fRadioRange;

	[Attribute(defvalue: "1.5", desc: "Slower vehicles are not detected, metres per second")]
	protected float m_fMinSpeed;

	[Attribute(defvalue: "6", desc: "Vehicles that follow within this time belong to the same report, seconds")]
	protected float m_fGroupTime;

	[RplProp()]
	protected int m_iNumber;

	protected ref array<ref Andx_FennekTrack> m_aTracks = {};
	protected ref array<IEntity> m_aSeen = {};
	protected ref array<string> m_aGroupTypes = {};
	protected ref array<int> m_aGroupCounts = {};
	protected ref array<string> m_aWaiting = {};
	protected vector m_vGroupDirection;
	protected float m_fGroupSpeed;
	protected float m_fGroupTimer;
	protected float m_fTimer;
	protected bool m_bFolded;

	static const float INTERVAL = 1;
	static const int MAX_WAITING = 8;

	// limits of the categories in kg. Weights in the game are a little below the real combat weights
	static const float WHEELED_MEDIUM = 4000;	// above jeeps, Humvee and vans, below the BRDM-2
	static const float WHEELED_HEAVY = 15000;
	static const int WHEELS_HEAVY = 8;			// BTR, LAV, Boxer
	static const float TRACKED_MEDIUM = 20000;	// above M113 and BMP: Bradley, Marder
	static const float TRACKED_HEAVY = 35000;	// main battle tanks

	//------------------------------------------------------------------------------------------------
	int GetNumber()
	{
		return m_iNumber;
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void SetNumber(int number)
	{
		m_iNumber = number;
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	Andx_FennekGroundSensorStoreComponent GetStore()
	{
		IEntity vehicle = Andx_CoreVehicle.FromId(m_VehicleId);
		if (!vehicle)
			return null;

		return Andx_FennekGroundSensorStoreComponent.Cast(vehicle.FindComponent(Andx_FennekGroundSensorStoreComponent));
	}

	//------------------------------------------------------------------------------------------------
	//! Held in both hands in front of the body
	override protected vector GetCarryOffset()
	{
		return "0 0.72 0.42";
	}

	//------------------------------------------------------------------------------------------------
	override void PickUp(IEntity user)
	{
		if (!CanPickUp(user))
			return;

		super.PickUp(user);
		m_aTracks.Clear();
		m_aSeen.Clear();
		m_aGroupTypes.Clear();
		m_aGroupCounts.Clear();
		OnStateChanged();
	}

	//------------------------------------------------------------------------------------------------
	override protected void OnStateChanged()
	{
		SetFolded(m_CarrierId.IsValid());
		super.OnStateChanged();
	}

	//------------------------------------------------------------------------------------------------
	protected void SetFolded(bool folded)
	{
		if (folded == m_bFolded)
			return;

		ResourceName model = m_sModel;
		if (folded)
			model = m_sPackedModel;

		Resource resource = Resource.Load(model);
		if (!resource.IsValid())
			return;

		GetOwner().SetObject(resource.GetResource().ToVObject(), "");
		m_bFolded = folded;
	}

	//------------------------------------------------------------------------------------------------
	//! Standing on open ground the station follows the slope
	override protected void Move(vector position, float yaw)
	{
		super.Move(position, yaw);

		BaseWorld world = GetOwner().GetWorld();
		if (m_CarrierId.IsValid() || Math.AbsFloat(world.GetSurfaceY(position[0], position[2]) - position[1]) > 0.1)
			return;

		vector transform[4];
		GetOwner().GetWorldTransform(transform);
		vector up = SCR_TerrainHelper.GetTerrainNormal(position, world);
		if (up[1] < 0.7)
			return;

		vector right = (up * transform[2]).Normalized();
		transform[0] = right;
		transform[1] = up;
		transform[2] = (right * up).Normalized();
		GetOwner().SetWorldTransform(transform);
		GetOwner().Update();
	}

	//------------------------------------------------------------------------------------------------
	override protected void Tick(IEntity owner)
	{
		super.Tick(owner);
		if (!owner)
			return;

		if (!Replication.IsServer())
			return;

		m_fTimer += owner.GetWorld().GetTimeSlice();
		if (m_fTimer < INTERVAL)
			return;

		if (!m_CarrierId.IsValid())
			Watch(owner, m_fTimer);

		Send();
		m_fTimer = 0;
	}

	//------------------------------------------------------------------------------------------------
	//! Collects everything that could be a ground vehicle
	protected bool OnFound(IEntity entity)
	{
		Vehicle vehicle = Vehicle.Cast(entity);
		if (vehicle && !m_aSeen.Contains(vehicle) && vehicle != Andx_CoreVehicle.FromId(m_VehicleId) && !vehicle.FindComponent(HelicopterControllerComponent))
			m_aSeen.Insert(vehicle);

		return true;
	}

	//------------------------------------------------------------------------------------------------
	protected void Watch(IEntity owner, float seconds)
	{
		m_aSeen.Clear();
		owner.GetWorld().QueryEntitiesBySphere(owner.GetOrigin(), m_fRange, OnFound, null, EQueryEntitiesFlags.DYNAMIC | EQueryEntitiesFlags.WITH_OBJECT);

		// vehicles that have left are forgotten after a few seconds, so that turning back at the edge is not a new contact
		for (int i = m_aTracks.Count() - 1; i >= 0; i--)
		{
			Andx_FennekTrack track = m_aTracks[i];
			if (track.m_Vehicle && m_aSeen.Contains(track.m_Vehicle))
				track.m_iMissed = 0;
			else
				track.m_iMissed++;

			if (!track.m_Vehicle || track.m_iMissed > 10)
				m_aTracks.Remove(i);
		}

		foreach (IEntity vehicle : m_aSeen)
		{
			Follow(vehicle, seconds);
		}

		if (m_aGroupTypes.IsEmpty())
			return;

		m_fGroupTimer -= seconds;
		if (m_fGroupTimer <= 0)
			Report();
	}

	//------------------------------------------------------------------------------------------------
	//! Speed comes from two positions, so it is right for every kind of vehicle and driver
	protected void Follow(IEntity vehicle, float seconds)
	{
		vector position = vehicle.GetOrigin();
		Andx_FennekTrack track;
		foreach (Andx_FennekTrack known : m_aTracks)
		{
			if (known.m_Vehicle == vehicle)
				track = known;
		}

		if (!track)
		{
			track = new Andx_FennekTrack();
			track.m_Vehicle = vehicle;
			track.m_vPosition = position;
			m_aTracks.Insert(track);
			return;
		}

		vector way = position - track.m_vPosition;
		way[1] = 0;
		track.m_vPosition = position;
		float speed = way.Length() / seconds;
		bool reported = track.m_fSpeed > 0;

		if (reported || speed < m_fMinSpeed)
			return;

		track.m_fSpeed = speed;
		float total;
		foreach (int number : m_aGroupCounts)
		{
			total += number;
		}

		m_fGroupSpeed = (m_fGroupSpeed * total + speed) / (total + 1);
		m_vGroupDirection = m_vGroupDirection * total + way.Normalized();
		m_vGroupDirection.Normalize();
		m_fGroupTimer = m_fGroupTime;

		string type = GetCategory(vehicle);
		int index = m_aGroupTypes.Find(type);
		if (index < 0)
		{
			m_aGroupTypes.Insert(type);
			m_aGroupCounts.Insert(1);
		}
		else
		{
			m_aGroupCounts[index] = m_aGroupCounts[index] + 1;
		}
	}

	//------------------------------------------------------------------------------------------------
	//! A ground sensor feels weight, axles and tracks, not the make: only a broad category.
	//! The game has no tracked vehicles yet, vehicles from other mods can have tracks already
	static string GetCategory(notnull IEntity vehicle)
	{
		float mass;
		Physics physics = vehicle.GetPhysics();
		if (physics)
			mass = physics.GetMass();

		if (vehicle.FindComponent(TrackedControllerComponent))
		{
			if (mass >= TRACKED_HEAVY)
				return "tracked, heavy";

			if (mass >= TRACKED_MEDIUM)
				return "tracked, medium";

			return "tracked, light";
		}

		int wheels;
		VehicleWheeledSimulation simulation = VehicleWheeledSimulation.Cast(vehicle.FindComponent(VehicleWheeledSimulation));
		if (simulation)
			wheels = simulation.WheelCount();

		// a BTR-70 weighs hardly more than a Fennek, its four axles make the difference
		if (wheels >= WHEELS_HEAVY || mass >= WHEELED_HEAVY)
			return "wheeled, heavy";

		if (mass >= WHEELED_MEDIUM)
			return "wheeled, medium";

		return "wheeled, light";
	}

	//------------------------------------------------------------------------------------------------
	static string GetCompassPoint(vector direction)
	{
		array<string> points = {"N", "NE", "E", "SE", "S", "SW", "W", "NW"};
		float angle = direction.ToYaw();
		if (angle < 0)
			angle += 360;

		int index = Math.Round(angle / 45);
		if (index > 7)
			index = 0;

		return points[index];
	}

	//------------------------------------------------------------------------------------------------
	//! One line: time|number of the station|grid|vehicles|km/h|direction|category=count;category=count
	protected void Report()
	{
		int total;
		string types;
		foreach (int i, string type : m_aGroupTypes)
		{
			total += m_aGroupCounts[i];
			if (i > 0)
				types += ";";

			types += type + "=" + m_aGroupCounts[i].ToString();
		}

		string time = "--:--";
		ChimeraWorld world = ChimeraWorld.CastFrom(GetOwner().GetWorld());
		if (world && world.GetTimeAndWeatherManager())
		{
			int hours, minutes, seconds;
			world.GetTimeAndWeatherManager().GetHoursMinutesSeconds(hours, minutes, seconds);
			time = hours.ToString(2) + ":" + minutes.ToString(2);
		}

		int speed = Math.Round(m_fGroupSpeed * 3.6 / 5) * 5;
		m_aWaiting.Insert(time + "|" + m_iNumber.ToString() + "|" + SCR_MapEntity.GetGridLabel(GetOwner().GetOrigin()) + "|" + total.ToString() + "|" + speed.ToString() + "|" + GetCompassPoint(m_vGroupDirection) + "|" + types);
		if (m_aWaiting.Count() > MAX_WAITING)
			m_aWaiting.RemoveOrdered(0);

		m_aGroupTypes.Clear();
		m_aGroupCounts.Clear();
		m_fGroupSpeed = 0;
		m_vGroupDirection = vector.Zero;
	}

	//------------------------------------------------------------------------------------------------
	//! Reports wait in the station until the vehicle is within radio range
	protected void Send()
	{
		if (m_aWaiting.IsEmpty())
			return;

		Andx_FennekGroundSensorStoreComponent store = GetStore();
		if (!store || vector.Distance(store.GetOwner().GetOrigin(), GetOwner().GetOrigin()) > m_fRadioRange)
			return;

		foreach (string line : m_aWaiting)
		{
			store.AddReport(line);
		}

		m_aWaiting.Clear();
	}
}

//! Carry the station or set it up.
class Andx_FennekGroundSensorAction : ScriptedUserAction
{
	protected Andx_FennekGroundSensorComponent m_Station;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Station = Andx_FennekGroundSensorComponent.Cast(pOwnerEntity.FindComponent(Andx_FennekGroundSensorComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Station && (!m_Station.GetCarrier() || m_Station.GetCarrier() == user);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (!CanBeShownScript(user))
			return false;

		if (!m_Station.GetCarrier() && Andx_CoreCarriedComponent.IsCarrying(user))
		{
			SetCannotPerformReason(Andx_CoreCarriedComponent.HANDS_FULL);
			return false;
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!m_Station || !Replication.IsServer())
			return;

		if (!m_Station.GetCarrier())
			m_Station.PickUp(pUserEntity);
		else if (m_Station.GetCarrier() == pUserEntity)
			m_Station.PutDown();
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Station && m_Station.GetCarrier())
			outName = "Set up ground sensor";
		else
			outName = "Fold and carry ground sensor";

		return true;
	}
}
